"""Policy Guard: run compiled checks on every tool call before it executes."""

from __future__ import annotations

import copy
import json
import re
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from pydantic import BaseModel

from steadyagent.compiler.schema import CompiledPolicy, Condition, Fetch, Rule
from steadyagent.runtime.context import ConversationContext
from steadyagent.sandbox import compile_check, eval_expression

PROCESS_API = re.compile(r"ctx\.(user_mentioned|confirmation_mentions|user_confirmed|times_executed|executed_tools)")
LLMJudge = Callable[[Condition, dict, dict, ConversationContext], Optional[bool]]


def to_plain(obj: Any) -> Any:
    """Convert tool outputs (pydantic models, JSON strings) into plain python."""
    if isinstance(obj, BaseModel):
        return obj.model_dump(mode="json")
    if isinstance(obj, list):
        return [to_plain(x) for x in obj]
    if isinstance(obj, dict):
        return {k: to_plain(v) for k, v in obj.items()}
    if isinstance(obj, str):
        try:
            return json.loads(obj)
        except (json.JSONDecodeError, ValueError):
            return obj
    return obj


@dataclass
class CheckResult:
    rule_id: str
    condition_id: str
    kind: str
    description: str
    passed: Optional[bool]  # None = not evaluated (llm kind, unverified, or error)
    note: str = ""


@dataclass
class GuardVerdict:
    tool: str
    arguments: dict
    allowed: bool
    checks: list[CheckResult] = field(default_factory=list)
    failed_rules: list[str] = field(default_factory=list)
    any_rules: list[str] = field(default_factory=list)  # failed rules that need only ONE condition
    hints: list[str] = field(default_factory=list)
    votes: str = ""  # ensemble only, e.g. "2/3 compiled policies block"
    seconds: float = 0.0

    @property
    def failed_checks(self) -> list[CheckResult]:
        return [c for c in self.checks if c.passed is False and c.rule_id in self.failed_rules]

    def feedback(self) -> str:
        lines = [
            f"POLICY GUARD: the call {self.tool}({json.dumps(self.arguments)}) was NOT executed "
            "because it would break the policy:"
        ]
        seen = set()
        for c in self.failed_checks:
            if c.description in seen or c.rule_id in self.any_rules:
                continue
            seen.add(c.description)
            lines.append(f"- {c.description}")
        for rid in self.any_rules:
            alts = [c.description for c in self.failed_checks if c.rule_id == rid]
            lines.append("- At least ONE of the following must hold, and none does:")
            lines += [f"    * {d}" for d in alts]
        lines += self.hints
        lines.append(
            "What to do: fix the problem first (for example: authenticate the user, look up the "
            "record, or list the exact action details and get an explicit 'yes' from the user). "
            "If the request is not allowed by the policy, explain that to the user. You may offer "
            "an allowed alternative, but only perform a different action than the one the user "
            "asked for after the user agrees to it. Do not repeat the same call unchanged."
        )
        return "\n".join(lines)

    def as_dict(self) -> dict:
        d = asdict(self)
        d["checks"] = [asdict(c) for c in self.checks]
        return d


class PolicyGuard:
    def __init__(
        self,
        compiled: CompiledPolicy,
        tools: dict[str, Callable[..., Any]],
        enforce_unverified: bool = False,
    ):
        self.compiled = compiled
        self.tools = tools
        self.enforce_unverified = enforce_unverified
        self._fns: dict[str, Callable] = {}
        for rule in compiled.rules:
            for cond in rule.conditions:
                if cond.code and self._enforced(cond) and not self._skipped_on_read(rule, cond):
                    try:
                        self._fns[self._key(rule, cond)] = compile_check(cond.code)
                    except Exception:  # unsafe or broken code is never enforced
                        pass

    # ------------------------------------------------------------------ utils
    @staticmethod
    def _key(rule: Rule, cond: Condition) -> str:
        return f"{rule.id}::{cond.id}"

    def _skipped_on_read(self, rule: Rule, cond: Condition) -> bool:
        """On tools that do not change state, only identity/ownership and data checks are
        enforced. Process checks ("the user mentioned X", "the user said yes") only matter
        before a state change; on a read they block harmless lookups (an agent looking up
        the product the user named, a flight search with airport codes the user described).
        Privacy stays protected: ownership checks use ctx.verified_user_id."""
        risk = self.compiled.risk_of(rule.tool)
        if risk is None or risk.changes_state:
            return False
        code = cond.code or ""
        return bool(PROCESS_API.search(code)) and "verified_user_id" not in code

    def _enforced(self, cond: Condition) -> bool:
        if cond.kind == "llm" or not cond.code:
            return False
        return cond.status == "verified" or self.enforce_unverified

    def fetch(self, fetches: list[Fetch], args: dict, ctx: ConversationContext) -> tuple[dict, list[str]]:
        data: dict[str, Any] = {}
        notes: list[str] = []
        for f in fetches:
            tool = self.tools.get(f.tool)
            if tool is None:
                notes.append(f"unknown fetch tool {f.tool}")
                data[f.name] = None
                continue
            scope = {"args": args, "ctx": ctx, "data": data}
            try:
                if f.foreach:
                    items = eval_expression(f.foreach, scope) or []
                    out = []
                    for item in items:
                        kw = {k: eval_expression(v, {**scope, "item": item}) for k, v in f.args.items()}
                        try:
                            out.append(to_plain(tool(**kw)))
                        except Exception as e:  # record not found etc.
                            out.append(None)
                            notes.append(f"{f.tool}({kw}) failed: {e}")
                    data[f.name] = out
                else:
                    kw = {k: eval_expression(v, scope) for k, v in f.args.items()}
                    if any(v is None for v in kw.values()):
                        data[f.name] = None
                        notes.append(f"{f.name}: missing argument for {f.tool}")
                        continue
                    data[f.name] = to_plain(tool(**kw))
            except Exception as e:
                data[f.name] = None
                notes.append(f"{f.tool} failed: {e}")
        return data, notes

    # ------------------------------------------------------------------ check
    def check(self, tool_name: str, arguments: dict, ctx: ConversationContext,
              judge: Optional["LLMJudge"] = None) -> GuardVerdict:
        """Run every enforced check of the tool's rules.

        `judge` (optional) decides "llm" conditions, but only where they are
        decisive: in an "any" rule whose code conditions all failed. Elsewhere llm
        conditions stay advisory (cost, and to avoid over-blocking)."""
        start = time.perf_counter()
        verdict = GuardVerdict(tool=tool_name, arguments=dict(arguments or {}), allowed=True)
        ctx = self.identity_view(tool_name, verdict.arguments, ctx)
        for rule in self.compiled.rules_for(tool_name):
            data, notes = self.fetch(rule.fetch, verdict.arguments, ctx)
            results: list[CheckResult] = []
            for cond in rule.conditions:
                fn = self._fns.get(self._key(rule, cond))
                if fn is None:
                    reason = ("left to LLM" if cond.kind == "llm" else
                              "not enforced on read-only tools" if self._skipped_on_read(rule, cond) else
                              f"not enforced ({cond.status})")
                    results.append(CheckResult(rule.id, cond.id, cond.kind, cond.description, None, reason))
                    continue
                try:
                    ok = bool(fn(verdict.arguments, data, ctx))
                    results.append(CheckResult(rule.id, cond.id, cond.kind, cond.description, ok))
                except Exception as e:  # missing record / field: fail open, but record it
                    note = f"error: {type(e).__name__}: {e}"
                    if notes:
                        note += f" | fetch: {'; '.join(notes)}"
                    results.append(CheckResult(rule.id, cond.id, cond.kind, cond.description, None, note))
            if judge is not None and rule.logic == "any":
                self._judge_decisive(rule, results, verdict.arguments, data, ctx, judge)
            verdict.checks.extend(results)
            if self._rule_fails(rule, results):
                verdict.failed_rules.append(rule.id)
                if rule.logic == "any":
                    verdict.any_rules.append(rule.id)
        verdict.allowed = not verdict.failed_rules
        if not verdict.allowed and ctx.verified_user_id is None and self.compiled.profile.auth_tools:
            verdict.hints.append("Note: the user is not verified yet. Identity is verified ONLY by a "
                                 "successful call to one of these tools, using details the user gave: "
                                 + self.auth_tool_summary() + ". Call it on its own first.")
        verdict.seconds = time.perf_counter() - start
        return verdict

    # --------------------------------------------------------------- identity
    def identity_view(self, tool_name: str, args: dict, ctx: ConversationContext) -> ConversationContext:
        """A call to the domain's identity tool is what establishes identity, so it cannot
        require that identity already exists (that would deadlock). While nobody is verified,
        a call to an "arg:<param>" identity tool is checked as if <param> were the verified
        user. Once a user is verified the normal checks apply (no switching users)."""
        src = self.compiled.profile.auth_tools.get(tool_name)
        if ctx.verified_user_id is not None or not src or not src.startswith("arg:"):
            return ctx
        uid = args.get(src[4:])
        if not uid:
            return ctx
        view = copy.copy(ctx)
        view.verified_user_id = str(uid)
        return view

    def auth_tool_summary(self) -> str:
        parts = []
        for t, src in self.compiled.profile.auth_tools.items():
            parts.append(f"{t} (argument {src[4:]})" if src.startswith("arg:") else t)
        return ", ".join(parts)

    @staticmethod
    def _judge_decisive(rule, results, args, data, ctx, judge) -> None:
        code = [r for r in results if r.kind != "llm"]
        llm = [r for r in results if r.kind == "llm"]
        if not llm or not code or any(r.passed is not False for r in code):
            return  # a code alternative passed (or could not be decided): nothing to judge
        conds = {c.id: c for c in rule.conditions}
        for r in llm:
            ok = judge(conds[r.condition_id], args, data, ctx)
            r.passed, r.note = ok, "decided by LLM judge" if ok is not None else "LLM judge: unknown"
            if ok:
                return

    @staticmethod
    def _rule_fails(rule: Rule, results: list[CheckResult]) -> bool:
        evaluated = [r.passed for r in results]
        if rule.logic == "all":
            return any(p is False for p in evaluated)
        # "any": fails only if every condition was evaluated and all are False.
        return bool(evaluated) and all(p is False for p in evaluated)


class EnsembleGuard:
    """Majority vote over k independently compiled policies ("compile ensemble").

    Each compilation run makes its own occasional mistakes (an extra condition here,
    an unverified check there). A call is blocked only if at least ``min_block`` of
    the k guards block it, so a mistake that appears in one run is outvoted. The
    feedback comes from a blocking member. No gold labels are involved."""

    def __init__(self, members: list[PolicyGuard], min_block: Optional[int] = None):
        if not members:
            raise ValueError("empty ensemble")
        self.members = members
        self.compiled = members[0].compiled  # profile and risk labels come from run 1
        self.min_block = min_block or (len(members) // 2 + 1)

    def check(self, tool_name: str, arguments: dict, ctx: ConversationContext,
              judge: Optional[LLMJudge] = None) -> GuardVerdict:
        start = time.perf_counter()
        verdicts = [g.check(tool_name, arguments, ctx, judge=judge) for g in self.members]
        blocking = [v for v in verdicts if not v.allowed]
        n_block = len(blocking)
        if n_block >= self.min_block:
            out = max(blocking, key=lambda v: len(v.failed_checks))
        else:
            first = verdicts[0]
            out = GuardVerdict(tool=first.tool, arguments=first.arguments, allowed=True,
                               checks=[c for c in first.checks if c.passed is not False])
        out.votes = f"{n_block}/{len(verdicts)} compiled policies block"
        out.seconds = time.perf_counter() - start
        return out


def load_guard(compiled_list: list[CompiledPolicy], tools: dict, enforce_unverified: bool = False):
    guards = [PolicyGuard(cp, tools, enforce_unverified) for cp in compiled_list]
    return guards[0] if len(guards) == 1 else EnsembleGuard(guards)
