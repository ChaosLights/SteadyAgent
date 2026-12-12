"""SteadyAgent: tau2 LLM agent + Policy Guard + Risk-based Consensus.

The agent keeps the official tau2 ``LLMAgent`` prompt and LLM call, and adds a
loop around each turn:

    propose -> guard check (every tool call, reads included)
            -> blocked?  feed the failed condition back, re-propose (<= 3 retries)
            -> high risk? sample N proposals, execute only if they agree,
                          otherwise ask the user a clarification question

Blocked attempts and votes stay inside the agent; the orchestrator (and thus
the tau2 evaluator) only ever sees the final message of each turn. Everything
that happened inside a turn is recorded in ``message.raw_data["steadyagent"]``
so it is saved with the simulation results.

Modes
-----
baseline   : plain tau2 LLMAgent behaviour (for the demo; the experiments use
             tau2's own ``llm_agent``)
guard      : Policy Guard only
consensus  : Risk-based Consensus only
full       : both
observe    : RQ2 observation mode - behaves exactly like the baseline, but for
             every state-changing call it also samples N-1 extra proposals and
             records whether they agree (never changes what is executed)
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Optional

from pydantic import ConfigDict

from tau2.agent.llm_agent import LLMAgent, LLMAgentState
from tau2.data_model.message import (
    AssistantMessage,
    MultiToolMessage,
    SystemMessage,
    ToolMessage,
    UserMessage,
)

from steadyagent.compiler.schema import CompiledPolicy
from steadyagent.config import COMPILED_DIR
from steadyagent.llm import UsageMeter, runtime_generate
from steadyagent.runtime.consensus import (
    CLARIFY_INSTRUCTION,
    describe_options,
    proposal_key,
    vote,
)
from steadyagent.runtime.context import ConversationContext
from steadyagent.runtime.guard import PolicyGuard, load_guard
from steadyagent.runtime.llm_judge import make_judge
from steadyagent.runtime.risk import ORDER, RiskModel

Mode = Literal["baseline", "guard", "consensus", "full", "observe"]

FALLBACK_REFUSAL = (
    "I'm sorry, but I can't complete that action because it is not allowed by our policy. "
    "Is there anything else I can help you with?"
)
FALLBACK_CLARIFY = (
    "Before I make this change, could you please confirm exactly which item, order or "
    "option you mean, so that I do the right thing?"
)
FORCE_TEXT_NOTE = (
    "Your proposed actions were blocked {n} times by the policy guard. Do not call a tool now. "
    "Reply to the user in plain text: explain what you cannot do and why (based on the policy), "
    "or offer an allowed alternative and ask whether they want it. If the request cannot be "
    "handled within your scope, you may transfer to a human agent in your next turn."
)


@dataclass
class SteadyConfig:
    mode: Mode = "full"
    num_samples: int = 3  # N proposals compared by consensus (incl. the original)
    vote_mode: Literal["unanimous", "majority"] = "unanimous"
    consensus_min_tier: str = "high"
    max_retries: int = 3  # re-proposals after a block
    max_clarifications_per_tool: int = 2
    enforce_unverified: bool = False
    llm_judge: bool = True  # decide "llm" conditions when they are decisive (see guard.py)
    ensemble: bool = True  # majority vote over compiled/runs/<domain>/run*/ when present
    compiled_path: Optional[str] = None

    @property
    def use_guard(self) -> bool:
        return self.mode in ("guard", "full")

    @property
    def use_consensus(self) -> bool:
        return self.mode in ("consensus", "full")


class SteadyAgentState(LLMAgentState):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    ctx: Any = None
    pending: dict = {}
    clarifications: dict = {}
    turn_log: list = []


@dataclass
class TurnRecord:
    """Everything that happened inside one agent turn (saved in raw_data)."""

    mode: str
    events: list = field(default_factory=list)
    usage: dict = field(default_factory=dict)
    wall_seconds: float = 0.0

    def add(self, kind: str, **payload) -> None:
        self.events.append({"type": kind, **payload})


def find_compiled_policy(tool_names: set[str], explicit: Optional[str] = None) -> Optional[CompiledPolicy]:
    """Pick the compiled policy whose tool set matches the agent's tools."""
    if explicit:
        return CompiledPolicy.model_validate_json(Path(explicit).read_text(encoding="utf-8"))
    best, best_overlap = None, 0
    for path in sorted(COMPILED_DIR.glob("*.policy.json")):
        try:
            cp = CompiledPolicy.model_validate_json(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        names = {r.tool for r in cp.risks}
        overlap = len(names & tool_names)
        if names <= tool_names and overlap > best_overlap:
            best, best_overlap = cp, overlap
    return best


def find_compiled_runs(domain: str) -> list[CompiledPolicy]:
    """Independently compiled runs used by the compile ensemble (compiled/runs/<domain>/runK/)."""
    out = []
    for path in sorted((COMPILED_DIR / "runs" / domain).glob("run*/*.policy.json")):
        out.append(CompiledPolicy.model_validate_json(path.read_text(encoding="utf-8")))
    return out


class SteadyAgent(LLMAgent):
    def __init__(
        self,
        tools,
        domain_policy: str,
        llm: str,
        llm_args: Optional[dict] = None,
        config: Optional[SteadyConfig] = None,
        compiled: Optional[CompiledPolicy] = None,
    ):
        super().__init__(tools=tools, domain_policy=domain_policy, llm=llm, llm_args=llm_args)
        self.cfg = config or SteadyConfig()
        self.tool_map = {t.name: t for t in tools}
        explicit = compiled is not None or bool(self.cfg.compiled_path)
        if compiled is None and self.cfg.mode != "baseline":
            compiled = find_compiled_policy(set(self.tool_map), self.cfg.compiled_path)
        if compiled is None and (self.cfg.use_guard or self.cfg.use_consensus):
            raise FileNotFoundError(
                "No compiled policy found for these tools. Run "
                "`python -m steadyagent.compiler --domain <retail|airline>` first."
            )
        self.compiled = compiled
        self.guard = None
        if compiled is not None and self.cfg.use_guard:
            runs = find_compiled_runs(compiled.domain) if (self.cfg.ensemble and not explicit) else []
            if len(runs) >= 2:
                self.compiled = compiled = runs[0]
                self.guard = load_guard(runs, self.tool_map, self.cfg.enforce_unverified)
            else:
                self.guard = PolicyGuard(compiled, self.tool_map, self.cfg.enforce_unverified)
        self.risk = RiskModel(compiled)

    # ------------------------------------------------------------------ state
    def get_init_state(self, message_history=None) -> SteadyAgentState:
        base = super().get_init_state(message_history)
        ctx = ConversationContext(auth_tools=dict(self.compiled.profile.auth_tools) if self.compiled else {})
        state = SteadyAgentState(
            system_messages=base.system_messages, messages=base.messages, ctx=ctx,
            pending={}, clarifications={}, turn_log=[],
        )
        for m in state.messages:  # replay history into the tracker
            self._observe_incoming(m, state, append=False)
            if isinstance(m, AssistantMessage):
                self._remember_outgoing(m, state)
        return state

    # ------------------------------------------------------- message intake
    def _observe_incoming(self, message, state: SteadyAgentState, append: bool = True) -> None:
        ctx: ConversationContext = state.ctx
        tool_msgs = message.tool_messages if isinstance(message, MultiToolMessage) else (
            [message] if isinstance(message, ToolMessage) else []
        )
        if isinstance(message, UserMessage):
            ctx.on_user_text(message.content)
            if append:
                state.messages.append(message)
        for tm in tool_msgs:
            call = state.pending.pop(tm.id, None)
            if call is not None:
                ctx.on_tool_result(call["name"], call["arguments"], tm.content, bool(tm.error))
            if append:
                state.messages.append(tm)

    def _remember_outgoing(self, msg: AssistantMessage, state: SteadyAgentState) -> None:
        for c in msg.tool_calls or []:
            state.pending[c.id] = {"name": c.name, "arguments": c.arguments}
        if msg.has_text_content() and not msg.is_tool_call():
            state.ctx.on_agent_text(msg.content)

    # ------------------------------------------------------------- LLM calls
    def _propose(self, messages, meter, purpose="propose", tool_choice=None) -> AssistantMessage:
        return runtime_generate(
            self.llm, messages, tools=self.tools, tool_choice=tool_choice,
            meter=meter, purpose=purpose, **self.llm_args,
        )

    def _sample(self, messages, n: int, meter) -> list[AssistantMessage]:
        if n <= 0:
            return []
        with ThreadPoolExecutor(max_workers=n) as pool:
            futures = [pool.submit(self._propose, messages, meter, "vote") for _ in range(n)]
            out = []
            for f in futures:
                try:
                    out.append(f.result())
                except Exception as e:  # a failed sample counts as "no opinion"
                    out.append(AssistantMessage(role="assistant", content=f"<sample failed: {e}>"))
            return out

    # ------------------------------------------------------------ main turn
    def generate_next_message(self, message, state: SteadyAgentState):
        t0 = time.perf_counter()
        self._observe_incoming(message, state)
        meter = UsageMeter()
        record = TurnRecord(mode=self.cfg.mode)

        if self.cfg.mode == "baseline":
            final = self._propose(state.system_messages + state.messages, meter)
        elif self.cfg.mode == "observe":
            final = self._observe_turn(state, meter, record)
        else:
            final = self._guarded_turn(state, meter, record)

        record.usage = meter.as_dict()
        record.wall_seconds = round(time.perf_counter() - t0, 3)
        final.raw_data = {"steadyagent": {
            "mode": record.mode, "events": record.events, "usage": record.usage,
            "wall_seconds": record.wall_seconds, "ctx": state.ctx.snapshot(),
        }}
        final.cost = meter.cost
        final.usage = {"prompt_tokens": meter.prompt_tokens, "completion_tokens": meter.completion_tokens}
        final.generation_time_seconds = record.wall_seconds
        state.messages.append(final)
        self._remember_outgoing(final, state)
        state.turn_log.append(final.raw_data["steadyagent"])
        return final, state

    # ---------------------------------------------------------- observe (RQ2)
    def _observe_turn(self, state, meter, record) -> AssistantMessage:
        history = state.system_messages + state.messages
        proposal = self._propose(history, meter)
        calls = proposal.tool_calls or []
        if calls and any(self.risk.changes_state(c.name) for c in calls):
            samples = self._sample(history, self.cfg.num_samples - 1, meter)
            keys = [proposal_key(proposal)] + [proposal_key(s) for s in samples]
            result = vote(keys, "unanimous")
            record.add("observe_vote", tool=calls[0].name, executed_key=keys[0], **result.as_dict())
        return proposal

    # ------------------------------------------------------- guard/consensus
    def _guarded_turn(self, state, meter, record) -> AssistantMessage:
        ctx: ConversationContext = state.ctx
        blocked = 0
        while True:
            history = state.system_messages + state.messages
            proposal = self._propose(history, meter)
            calls = proposal.tool_calls or []
            if not calls:
                record.add("reply")
                return proposal

            # 1) Policy Guard on every call in the proposal
            if self.guard is not None:
                judge_log: list = []
                judge = make_judge(meter, log=judge_log) if self.cfg.llm_judge else None
                verdicts = [self.guard.check(c.name, c.arguments, ctx, judge=judge) for c in calls]
                for c, v in zip(calls, verdicts):
                    record.add("guard", tool=c.name, arguments=c.arguments, allowed=v.allowed,
                               checks=[ch.__dict__ for ch in v.checks], attempt=blocked,
                               judge=judge_log, votes=v.votes)
                if not all(v.allowed for v in verdicts):
                    blocked += 1
                    self._append_block_feedback(state, proposal, calls, verdicts)
                    if blocked > self.cfg.max_retries:
                        return self._forced_reply(state, meter, record, blocked)
                    continue

            # 2) Risk-based Consensus on high-risk calls
            if self.cfg.use_consensus:
                decision = self._consensus(state, history, proposal, meter, record)
                if decision is not None:
                    return decision
            return proposal

    def _append_block_feedback(self, state, proposal, calls, verdicts) -> None:
        state.messages.append(proposal)
        for c, v in zip(calls, verdicts):
            content = v.feedback() if not v.allowed else (
                "NOT EXECUTED: another call in the same message was blocked. Make one call at a time."
            )
            state.messages.append(ToolMessage(
                id=c.id, role="tool", content=content, requestor="assistant", error=True,
            ))

    def _forced_reply(self, state, meter, record, blocked: int) -> AssistantMessage:
        note = SystemMessage(role="system", content=FORCE_TEXT_NOTE.format(n=blocked))
        try:
            msg = self._propose(state.system_messages + state.messages + [note], meter,
                                purpose="forced_reply", tool_choice="none")
        except Exception:
            msg = None
        if msg is None or msg.is_tool_call() or not msg.has_text_content():
            msg = AssistantMessage(role="assistant", content=FALLBACK_REFUSAL)
        record.add("forced_reply", blocked=blocked)
        return msg

    def _consensus(self, state, history, proposal, meter, record) -> Optional[AssistantMessage]:
        ctx: ConversationContext = state.ctx
        call = proposal.tool_calls[0]
        risk = self.risk.assess(call.name, call.arguments, ctx)
        record.add("risk", **risk.as_dict())
        if ORDER[risk.tier] < ORDER[self.cfg.consensus_min_tier]:
            return None
        if state.clarifications.get(call.name, 0) >= self.cfg.max_clarifications_per_tool:
            record.add("consensus_skipped", reason="clarification limit reached")
            return None
        samples = self._sample(history, self.cfg.num_samples - 1, meter)
        keys = [proposal_key(proposal)] + [proposal_key(s) for s in samples]
        result = vote(keys, self.cfg.vote_mode)
        record.add("vote", tool=call.name, **result.as_dict())
        if result.agree:
            if result.winner == keys[0]:
                return None  # execute the original proposal
            # majority picked a different option: use that sample if it passes the guard
            for s, k in zip(samples, keys[1:]):
                if k != result.winner:
                    continue
                if s.is_tool_call() and self.guard is not None:
                    judge = make_judge(meter) if self.cfg.llm_judge else None
                    v = [self.guard.check(c.name, c.arguments, ctx, judge=judge) for c in s.tool_calls]
                    if not all(x.allowed for x in v):
                        break
                return s
        # disagreement -> clarification question
        state.clarifications[call.name] = state.clarifications.get(call.name, 0) + 1
        note = SystemMessage(role="system", content=CLARIFY_INSTRUCTION.format(
            options=describe_options(result.counts)))
        try:
            msg = self._propose(history + [note], meter, purpose="clarify", tool_choice="none")
        except Exception:
            msg = None
        if msg is None or msg.is_tool_call() or not msg.has_text_content():
            msg = AssistantMessage(role="assistant", content=FALLBACK_CLARIFY)
        record.add("clarify", question=msg.content)
        return msg


# --------------------------------------------------------------------------- #
# tau2 registration
# --------------------------------------------------------------------------- #

VARIANTS: dict[str, dict] = {
    "steady_baseline": {"mode": "baseline"},
    "steady_guard": {"mode": "guard"},
    "steady_consensus": {"mode": "consensus"},
    "steady_full": {"mode": "full"},
    "steady_consensus_majority": {"mode": "consensus", "vote_mode": "majority"},
    "steady_full_majority": {"mode": "full", "vote_mode": "majority"},
    "steady_observe": {"mode": "observe"},
}


def make_factory(**overrides):
    def factory(tools, domain_policy, **kwargs):
        cfg = SteadyConfig(**overrides)
        return SteadyAgent(
            tools=tools,
            domain_policy=domain_policy,
            llm=kwargs.get("llm"),
            llm_args=kwargs.get("llm_args"),
            config=cfg,
        )
    return factory


def register_agents() -> list[str]:
    """Register all SteadyAgent variants in tau2's registry (idempotent)."""
    from tau2.registry import registry

    names = []
    for name, overrides in VARIANTS.items():
        if registry.get_agent_factory(name) is None:
            registry.register_agent_factory(make_factory(**overrides), name)
        names.append(name)
    return names
