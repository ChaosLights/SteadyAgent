"""Offline policy compiler.

    policy text + tools + sample records
      -> (A) domain profile + tool risk labels
      -> (B) per tool: split policy into rules / atomic typed conditions
      -> (C) per tool: ground terms in real fields, emit fetch specs + pure checks
      -> (D) per tool: LLM-generated should-pass / should-block tests
      -> (E) automatic validation: static safety, execution on real records,
             field-existence, tests; one repair round; failing checks are kept
             as "unverified" and are NOT enforced at runtime.

No human edits the output. Usage:

    python -m steadyagent.compiler --domain retail [--model claude-sonnet-5-5]
"""

from __future__ import annotations

import copy
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal, Optional

from loguru import logger
from pydantic import BaseModel, Field

from steadyagent.compiler import prompts as P
from steadyagent.compiler.introspect import (
    build_env,
    dumps,
    linked_samples,
    policy_sha,
    sample_records,
    tool_specs,
)
from steadyagent.compiler.schema import (
    CompiledPolicy,
    Condition,
    DomainProfile,
    Fetch,
    Rule,
    ToolRisk,
)
from steadyagent.config import COMPILED_DIR, DEFAULT_COMPILER_MODEL
from steadyagent.llm import UsageMeter, structured_call
from steadyagent.runtime.context import ConversationContext
from steadyagent.runtime.guard import PolicyGuard, to_plain
from steadyagent.sandbox import UnsafeCode, compile_check, strictify, validate_check_source

# --------------------------------------------------------------------------- #
# Structured-output models (kept flat: lists of key/value pairs, no free dicts)
# --------------------------------------------------------------------------- #


class AuthToolOut(BaseModel):
    tool: str
    user_id_source: str = Field(description="'result' or 'arg:<param>'")


class RiskOut(BaseModel):
    tool: str
    changes_state: bool
    reversible: bool
    involves_money: bool
    rationale: str


class ProfileOut(BaseModel):
    auth_tools: list[AuthToolOut]
    risks: list[RiskOut]


class CondDraft(BaseModel):
    id: str
    kind: Literal["data", "conversation", "llm"]
    uses: list[Literal["data", "conversation"]]
    description: str
    policy_quote: str


class RuleDraft(BaseModel):
    id: str
    description: str
    logic: Literal["all", "any"]
    conditions: list[CondDraft]


class ExtractOut(BaseModel):
    rules: list[RuleDraft]


class ArgExpr(BaseModel):
    param: str
    expr: str


class FetchOut(BaseModel):
    name: str
    tool: str
    args: list[ArgExpr]
    foreach: Optional[str] = Field(description="iterable expression or null")


class CodeOut(BaseModel):
    condition_id: str
    code: str


class RuleCodeOut(BaseModel):
    rule_id: str
    fetch: list[FetchOut]
    checks: list[CodeOut]


class CodegenOut(BaseModel):
    rules: list[RuleCodeOut]


class CtxState(BaseModel):
    verified_user_id: Optional[str]
    user_confirmed: bool
    confirmation_text: str
    user_texts: list[str]


class PatchOut(BaseModel):
    fetch_name: str
    path: str
    value_json: str


class CaseOut(BaseModel):
    name: str
    condition_id: str
    args_json: str
    ctx: CtxState
    patches: list[PatchOut]
    expect: Literal["pass", "block"]


class CasesOut(BaseModel):
    tests: list[CaseOut]


class FetchFix(BaseModel):
    rule_id: str
    fetch: list[FetchOut]


class RepairOut(BaseModel):
    code_fixes: list[CodeOut]
    fetch_fixes: list[FetchFix]
    wrong_tests: list[str]


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #


def risk_tier(r: RiskOut) -> str:
    if not r.changes_state:
        return "low"
    if r.involves_money or not r.reversible:
        return "high"
    return "medium"


def _fetch_from_out(f: FetchOut) -> Fetch:
    return Fetch(name=f.name, tool=f.tool, args={a.param: a.expr for a in f.args}, foreach=f.foreach)


def _apply_patch(data: dict, patch: PatchOut) -> bool:
    """Apply a patch in place; return False if the path does not exist."""
    target = data.get(patch.fetch_name)
    parts = [p for p in patch.path.split(".") if p != ""]
    if target is None or not parts:
        return False
    try:
        value = json.loads(patch.value_json)
    except (json.JSONDecodeError, ValueError):
        value = patch.value_json
    cur = target
    for i, part in enumerate(parts):
        last = i == len(parts) - 1
        if isinstance(cur, list):
            if not part.lstrip("-").isdigit() or int(part) >= len(cur):
                return False
            if last:
                cur[int(part)] = value
            else:
                cur = cur[int(part)]
        elif isinstance(cur, dict):
            if part not in cur:
                return False
            if last:
                cur[part] = value
            else:
                cur = cur[part]
        else:
            return False
    return True


# --------------------------------------------------------------------------- #
# compiler
# --------------------------------------------------------------------------- #


class PolicyCompiler:
    def __init__(self, domain: str, model: str = DEFAULT_COMPILER_MODEL, workers: int = 4):
        self.domain = domain
        self.model = model
        self.workers = workers
        self.env = build_env(domain)
        self.policy = self.env.get_policy()
        self.specs = tool_specs(self.env)
        self.spec_by_name = {s["name"]: s for s in self.specs}
        self.tools = {t.name: t for t in self.env.get_tools()}
        self.samples = {"collections": sample_records(self.env), "linked": linked_samples(self.env)}
        self.meter = UsageMeter()
        self.tests: dict[str, list[CaseOut]] = {}

    # ---- (A)
    def profile(self) -> tuple[DomainProfile, list[ToolRisk]]:
        tools = [{"name": s["name"], "description": s["description"],
                  "parameters": list(s["parameters"].get("properties", {}))} for s in self.specs]
        out = structured_call(
            ProfileOut, P.PROFILE_SYSTEM,
            P.PROFILE_USER.format(policy=self.policy, tools=dumps(tools)),
            model=self.model, meter=self.meter, purpose="profile",
        )
        profile = DomainProfile(auth_tools={a.tool: a.user_id_source for a in out.auth_tools
                                            if a.tool in self.spec_by_name})
        risks = [ToolRisk(tool=r.tool, changes_state=r.changes_state, reversible=r.reversible,
                          involves_money=r.involves_money, tier=risk_tier(r), rationale=r.rationale)
                 for r in out.risks if r.tool in self.spec_by_name]
        missing = set(self.spec_by_name) - {r.tool for r in risks}
        for name in missing:  # be safe: unknown -> treat as high risk state change
            risks.append(ToolRisk(tool=name, changes_state=True, reversible=False,
                                  involves_money=False, tier="high", rationale="not labeled"))
        return profile, risks

    # ---- (B)
    def extract(self, tool: str) -> list[RuleDraft]:
        tool_list = "\n".join(f"- {s['name']}: {s['description'].splitlines()[0] if s['description'] else ''}"
                              for s in self.specs)
        spec = {k: v for k, v in self.spec_by_name[tool].items() if k != "returns"}
        out = structured_call(
            ExtractOut, P.EXTRACT_SYSTEM,
            P.EXTRACT_USER.format(policy=self.policy, tool_list=tool_list, tool=dumps(spec),
                                  tool_name=tool, ctx_api=P.CTX_API),
            model=self.model, meter=self.meter, purpose="extract",
        )
        return out.rules

    def _read_tools(self, risks: list[ToolRisk]) -> list[dict]:
        ro = {r.tool for r in risks if not r.changes_state}
        return [self.spec_by_name[n] for n in self.spec_by_name if n in ro]

    # ---- (C)
    def codegen(self, tool: str, drafts: list[RuleDraft], risks: list[ToolRisk]) -> list[Rule]:
        rules = [Rule(id=d.id, tool=tool, description=d.description, logic=d.logic,
                      conditions=[Condition(id=c.id, kind=c.kind, uses=c.uses, description=c.description,
                                            policy_quote=c.policy_quote,
                                            status="llm" if c.kind == "llm" else "unverified")
                                  for c in d.conditions])
                 for d in drafts]
        if not any(c.kind != "llm" for r in rules for c in r.conditions):
            return rules
        spec = {k: v for k, v in self.spec_by_name[tool].items() if k != "returns"}
        out = structured_call(
            CodegenOut, P.CODEGEN_SYSTEM,
            P.CODEGEN_USER.format(tool=dumps(spec), rules=dumps([d.model_dump() for d in drafts]),
                                  read_tools=dumps(self._read_tools(risks), 30000),
                                  samples=dumps(self.samples, 24000), ctx_api=P.CTX_API,
                                  sandbox_rules=P.SANDBOX_RULES),
            model=self.model, meter=self.meter, purpose="codegen",
        )
        by_rule = {r.rule_id: r for r in out.rules}
        for rule in rules:
            rc = by_rule.get(rule.id)
            if rc is None:
                continue
            rule.fetch = [_fetch_from_out(f) for f in rc.fetch]
            code = {c.condition_id: c.code for c in rc.checks}
            for cond in rule.conditions:
                if cond.kind != "llm" and cond.id in code:
                    cond.code = code[cond.id]
        return rules

    # ---- (D)
    def make_tests(self, tool: str, rules: list[Rule], only: Optional[list[str]] = None) -> list[CaseOut]:
        if not any(c.code for r in rules for c in r.conditions):
            return []
        spec = {k: v for k, v in self.spec_by_name[tool].items() if k != "returns"}
        prompt = P.TESTS_USER.format(tool=dumps(spec), compiled=dumps([r.model_dump() for r in rules]),
                                     samples=dumps(self.samples, 24000), ctx_api=P.CTX_API)
        if only:
            prompt += ("\n\nWrite tests ONLY for these condition ids (they have no valid test yet): "
                       + ", ".join(only))
        out = structured_call(CasesOut, P.TESTS_SYSTEM, prompt, model=self.model, meter=self.meter,
                              purpose="tests" if not only else "tests_extra")
        return out.tests

    # ---- (E)
    def _run_test(self, guard: PolicyGuard, rule: Rule, cond: Condition, fn, test: CaseOut):
        """Return (status, message). status in {"ok", "fail", "invalid", "missing_field", "error"}."""
        try:
            args = json.loads(test.args_json)
            assert isinstance(args, dict)
        except Exception:
            return "invalid", "args_json is not a JSON object"
        ctx = ConversationContext.from_state(test.ctx.model_dump())
        data, notes = guard.fetch(rule.fetch, args, ctx)
        # field existence on the real (unpatched) records
        try:
            fn(args, strictify(copy.deepcopy(data)), ctx)
        except KeyError as e:
            if "missing field" in str(e):
                return "missing_field", f"{e} (real records: {notes or 'fetched ok'})"
        except Exception:
            pass
        patched = copy.deepcopy(data)
        for p in test.patches:
            if not _apply_patch(patched, p):
                return "invalid", f"patch path does not exist: {p.fetch_name}.{p.path}"
        try:
            got = bool(fn(args, strictify(patched), ctx))
        except KeyError as e:
            if "missing field" in str(e):
                return "missing_field", str(e)
            return "error", f"KeyError: {e}"
        except Exception as e:
            return "error", f"{type(e).__name__}: {e}"
        want = test.expect == "pass"
        if got != want:
            return "fail", (f"test '{test.name}' expected {test.expect} but check returned {got}; "
                            f"args={args}; patches={[p.model_dump() for p in test.patches]}; "
                            f"fetch notes={notes}")
        return "ok", ""

    def validate(self, rules: list[Rule], tests: list[CaseOut]) -> dict[str, list[str]]:
        """Validate in place: sets cond.status and notes. Returns failures by condition id."""
        tmp = CompiledPolicy(domain=self.domain, compiler_model=self.model, policy_sha="",
                             profile=DomainProfile(), risks=[], rules=rules)
        guard = PolicyGuard(tmp, self.tools, enforce_unverified=True)
        failures: dict[str, list[str]] = {}
        for rule in rules:
            for cond in rule.conditions:
                if cond.kind == "llm":
                    cond.status = "llm"
                    continue
                notes: list[str] = []
                if not cond.code:
                    failures[cond.id] = ["no code generated"]
                    cond.status, cond.validation_notes = "unverified", ["no code generated"]
                    continue
                try:
                    validate_check_source(cond.code)
                    fn = compile_check(cond.code)
                except (UnsafeCode, Exception) as e:
                    failures[cond.id] = [f"static validation failed: {e}"]
                    cond.status, cond.validation_notes = "unverified", failures[cond.id]
                    continue
                for f in rule.fetch:
                    if f.tool not in self.tools:
                        notes.append(f"fetch uses unknown tool {f.tool}")
                my_tests = [t for t in tests if t.condition_id == cond.id]
                n_ok, problems = 0, []
                for t in my_tests:
                    status, msg = self._run_test(guard, rule, cond, fn, t)
                    if status == "ok":
                        n_ok += 1
                    elif status == "invalid":
                        notes.append(f"invalid test {t.name}: {msg}")
                    else:
                        problems.append(f"[{status}] {msg}")
                notes.append(f"tests passed: {n_ok}/{len(my_tests)}")
                if problems or n_ok == 0 or any("unknown tool" in n for n in notes):
                    failures[cond.id] = problems or ["no valid test ran"] + notes
                    cond.status = "unverified"
                else:
                    cond.status = "verified"
                cond.validation_notes = notes + problems
        return failures

    def repair(self, tool: str, rules: list[Rule], tests: list[CaseOut],
               failures: dict[str, list[str]]) -> tuple[list[Rule], list[CaseOut]]:
        spec = {k: v for k, v in self.spec_by_name[tool].items() if k != "returns"}
        failing_tests = [t.model_dump() for t in tests if t.condition_id in failures]
        out = structured_call(
            RepairOut, P.CODEGEN_SYSTEM,
            P.REPAIR_USER.format(tool_name=tool, tool=dumps(spec),
                                 compiled=dumps([r.model_dump() for r in rules]),
                                 failures=dumps({"failures": failures, "tests": failing_tests}, 20000),
                                 samples=dumps(self.samples, 24000), ctx_api=P.CTX_API,
                                 sandbox_rules=P.SANDBOX_RULES),
            model=self.model, meter=self.meter, purpose="repair",
        )
        code = {c.condition_id: c.code for c in out.code_fixes}
        fetch = {f.rule_id: f.fetch for f in out.fetch_fixes}
        for rule in rules:
            if rule.id in fetch:
                rule.fetch = [_fetch_from_out(f) for f in fetch[rule.id]]
            for cond in rule.conditions:
                if cond.id in code:
                    cond.code = code[cond.id]
        wrong = set(out.wrong_tests)
        return rules, [t for t in tests if t.name not in wrong]

    # ---- per tool pipeline
    def compile_tool(self, tool: str, risks: list[ToolRisk]) -> tuple[list[Rule], list[CaseOut]]:
        drafts = self.extract(tool)
        rules = self.codegen(tool, drafts, risks)
        tests = self.make_tests(tool, rules)
        failures = self.validate(rules, tests)
        if failures:
            logger.info(f"[{tool}] {len(failures)} condition(s) failed validation; repairing")
            try:
                rules, tests = self.repair(tool, rules, tests, failures)
                self.validate(rules, tests)
            except Exception as e:
                logger.warning(f"[{tool}] repair failed: {e}")
        # Conditions that could not be verified only because no valid test exists
        # get one targeted round of extra tests (code is unchanged).
        untested = [c.id for r in rules for c in r.conditions
                    if c.kind != "llm" and c.code and c.status != "verified"
                    and not any(n.startswith("tests passed:") and not n.startswith("tests passed: 0/")
                                for n in c.validation_notes)
                    and not any(p.startswith("[fail]") for p in c.validation_notes)]
        if untested:
            logger.info(f"[{tool}] no valid tests for {untested}; generating extra tests")
            try:
                tests = tests + self.make_tests(tool, rules, only=untested)
                self.validate(rules, tests)
            except Exception as e:
                logger.warning(f"[{tool}] extra tests failed: {e}")
        return rules, tests

    def run(self, only_tools: Optional[list[str]] = None) -> CompiledPolicy:
        t0 = time.perf_counter()
        profile, risks = self.profile()
        names = only_tools or list(self.spec_by_name)
        rules: list[Rule] = []
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            futures = {n: pool.submit(self.compile_tool, n, risks) for n in names}
            for n, fut in futures.items():
                try:
                    r, t = fut.result()
                    rules.extend(r)
                    self.tests[n] = t
                except Exception as e:
                    logger.error(f"[{n}] compilation failed: {e}")
        stats = self._stats(rules)
        stats.update({"usage": self.meter.as_dict(), "seconds": round(time.perf_counter() - t0, 1)})
        return CompiledPolicy(domain=self.domain, compiler_model=self.model,
                              policy_sha=policy_sha(self.policy), profile=profile,
                              risks=risks, rules=rules, stats=stats)

    @staticmethod
    def _stats(rules: list[Rule]) -> dict:
        conds = [c for r in rules for c in r.conditions]
        by_kind = {k: sum(c.kind == k for c in conds) for k in ("data", "conversation", "llm")}
        return {
            "rules": len(rules),
            "conditions": len(conds),
            "by_kind": by_kind,
            "verified": sum(c.status == "verified" for c in conds),
            "unverified": sum(c.status == "unverified" for c in conds),
            "tools_with_rules": len({r.tool for r in rules}),
        }


# --------------------------------------------------------------------------- #
# outputs
# --------------------------------------------------------------------------- #


def write_outputs(cp: CompiledPolicy, tests: dict[str, list], out_dir: Path = COMPILED_DIR) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "policy": out_dir / f"{cp.domain}.policy.json",
        "checks": out_dir / f"{cp.domain}_checks.py",
        "tests": out_dir / f"{cp.domain}.tests.json",
        "report": out_dir / f"{cp.domain}.report.md",
    }
    paths["policy"].write_text(cp.model_dump_json(indent=2), encoding="utf-8")
    paths["tests"].write_text(json.dumps({k: [t.model_dump() for t in v] for k, v in tests.items()},
                                         indent=1), encoding="utf-8")
    # human-readable module of pure functions (the runtime loads the JSON)
    lines = [f'"""Checks compiled automatically from the {cp.domain} policy by {cp.compiler_model}.',
             "Generated file - do not edit. Each function returns True when the call is allowed.", '"""', ""]
    for r in cp.rules:
        lines.append(f"# ---- rule {r.id} on {r.tool} ({r.logic.upper()}): {r.description}")
        for f in r.fetch:
            lines.append(f"#   fetch {f.name} = {f.tool}({f.args})" + (f" for item in {f.foreach}" if f.foreach else ""))
        for c in r.conditions:
            lines.append(f"# [{c.kind}/{c.status}] {c.description}")
            if c.code:
                lines.append(c.code.strip())
            lines.append("")
    paths["checks"].write_text("\n".join(lines), encoding="utf-8")
    s = cp.stats
    rep = [f"# Compiled policy: {cp.domain}", "",
           f"- compiler model: `{cp.compiler_model}`", f"- policy sha: `{cp.policy_sha}`",
           f"- rules: {s.get('rules')} | conditions: {s.get('conditions')} {s.get('by_kind')}",
           f"- verified checks: {s.get('verified')} | unverified (not enforced): {s.get('unverified')}",
           f"- compile cost: ${s.get('usage', {}).get('cost', 0):.3f} in {s.get('seconds')} s",
           f"- auth tools: {cp.profile.auth_tools}", "", "## Risk tiers", "",
           "| tool | changes state | reversible | money | tier |", "|---|---|---|---|---|"]
    for r in cp.risks:
        rep.append(f"| {r.tool} | {r.changes_state} | {r.reversible} | {r.involves_money} | {r.tier} |")
    rep += ["", "## Rules", ""]
    for r in cp.rules:
        rep.append(f"### {r.tool} - {r.id} ({r.logic})")
        for c in r.conditions:
            rep.append(f"- [{c.kind}, {c.status}] {c.description}")
        rep.append("")
    paths["report"].write_text("\n".join(rep), encoding="utf-8")
    return paths
