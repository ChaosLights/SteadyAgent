"""Guard and agent-loop tests on the real retail environment with a stub LLM
(no API calls)."""

import json

import pytest
from tau2.data_model.message import AssistantMessage, ToolCall, ToolMessage, UserMessage

import steadyagent.agent as agent_mod
from steadyagent.agent import SteadyAgent, SteadyConfig
from steadyagent.eval.gold import GoldContext, check_retail
from steadyagent.runtime.context import ConversationContext
from steadyagent.runtime.guard import PolicyGuard
from steadyagent.runtime.risk import RiskModel


def _ctx(user_id=None, confirmed_text=None):
    ctx = ConversationContext(auth_tools={"find_user_id_by_email": "result"})
    ctx.verified_user_id = user_id
    if confirmed_text:
        ctx.on_agent_text(confirmed_text)
        ctx.on_user_text("Yes, please go ahead.")
    return ctx


def _guard(env, policy):
    return PolicyGuard(policy, {t.name: t for t in env.get_tools()})


def test_guard_allows_compliant_cancel(retail_env, retail_policy, pending_order):
    g = _guard(retail_env, retail_policy)
    oid = pending_order.order_id
    ctx = _ctx(pending_order.user_id, f"I will cancel order {oid} (no longer needed). OK?")
    v = g.check("cancel_pending_order", {"order_id": oid, "reason": "no longer needed"}, ctx)
    assert v.allowed, v.as_dict()


def test_guard_blocks_wrong_status(retail_env, retail_policy, delivered_order):
    g = _guard(retail_env, retail_policy)
    oid = delivered_order.order_id
    ctx = _ctx(delivered_order.user_id, f"I will cancel order {oid}. OK?")
    v = g.check("cancel_pending_order", {"order_id": oid, "reason": "no longer needed"}, ctx)
    assert not v.allowed
    assert "pending" in v.feedback()


def test_guard_blocks_other_users_order_and_missing_confirmation(retail_env, retail_policy, pending_order):
    g = _guard(retail_env, retail_policy)
    oid = pending_order.order_id
    v = g.check("cancel_pending_order", {"order_id": oid, "reason": "no longer needed"}, _ctx("someone_else"))
    failed = {c.condition_id for c in v.failed_checks}
    assert {"cancel_owner", "cancel_confirmed"} <= failed
    # reads are checked too
    r = g.check("get_order_details", {"order_id": oid}, _ctx("someone_else"))
    assert not r.allowed


def test_unknown_record_fails_open(retail_env, retail_policy):
    g = _guard(retail_env, retail_policy)
    ctx = _ctx("u", "cancel #W0000000? yes")
    v = g.check("cancel_pending_order", {"order_id": "#W0000000", "reason": "no longer needed"}, ctx)
    assert all(c.condition_id != "cancel_status_pending" or c.passed is not False for c in v.checks)


def test_risk_escalation(retail_policy):
    risk = RiskModel(retail_policy)
    ctx = _ctx("u")
    assert risk.assess("modify_user_address", {"user_id": "u", "city": "A"}, ctx).tier == "medium"
    ctx.on_tool_result("modify_user_address", {"user_id": "u", "city": "A"}, "{}", False)
    assert risk.assess("modify_user_address", {"user_id": "u", "city": "B"}, ctx).tier == "high"


# ------------------------------------------------------------- agent loop
class ScriptedLLM:
    """Returns pre-written AssistantMessages in order (thread-safe enough for tests)."""

    def __init__(self, script):
        self.script = list(script)
        self.calls = []

    def __call__(self, model, messages, tools=None, tool_choice=None, meter=None, purpose="agent", **kw):
        self.calls.append(purpose)
        item = self.script.pop(0)
        if callable(item):
            item = item(purpose)
        msg = item.model_copy(deep=True)
        msg.usage = {"prompt_tokens": 100, "completion_tokens": 10}
        if meter is not None:
            meter.add(model, 100, 10, 0.01, purpose)
        return msg


def _call(name, **args):
    return AssistantMessage(role="assistant", content=None,
                            tool_calls=[ToolCall(id=f"t_{name}", name=name, arguments=args)])


def _text(t):
    return AssistantMessage(role="assistant", content=t)


@pytest.fixture()
def make_agent(retail_env, retail_policy, monkeypatch):
    def _make(script, **cfg):
        llm = ScriptedLLM(script)
        monkeypatch.setattr(agent_mod, "runtime_generate", llm)
        a = SteadyAgent(tools=retail_env.get_tools(), domain_policy=retail_env.get_policy(),
                        llm="anthropic/claude-haiku-5-5", llm_args={},
                        config=SteadyConfig(**cfg), compiled=retail_policy)
        return a, llm
    return _make


def test_agent_blocks_then_replies(make_agent, delivered_order):
    oid = delivered_order.order_id
    agent, llm = make_agent([
        _call("cancel_pending_order", order_id=oid, reason="no longer needed"),
        _text("Sorry, this order was already delivered, so it cannot be cancelled."),
    ], mode="guard")
    state = agent.get_init_state()
    state.ctx.verified_user_id = delivered_order.user_id
    msg, state = agent.generate_next_message(UserMessage(role="user", content="Cancel my order " + oid), state)
    assert not msg.is_tool_call()
    events = msg.raw_data["steadyagent"]["events"]
    assert any(e["type"] == "guard" and not e["allowed"] for e in events)
    # blocked attempt + feedback stay in the agent's private history
    assert any(isinstance(m, ToolMessage) and "POLICY GUARD" in (m.content or "") for m in state.messages)
    assert msg.cost and msg.cost > 0


def test_agent_forced_reply_after_retries(make_agent, delivered_order):
    oid = delivered_order.order_id
    bad = _call("cancel_pending_order", order_id=oid, reason="no longer needed")
    agent, llm = make_agent([bad, bad, bad, bad, _text("I cannot cancel a delivered order.")],
                            mode="guard", max_retries=3)
    state = agent.get_init_state()
    state.ctx.verified_user_id = delivered_order.user_id
    msg, _ = agent.generate_next_message(UserMessage(role="user", content="cancel " + oid), state)
    assert msg.content == "I cannot cancel a delivered order."
    assert llm.calls.count("propose") == 4 and llm.calls[-1] == "forced_reply"


def test_consensus_disagreement_asks_clarification(make_agent, pending_order):
    oid = pending_order.order_id
    script = [
        _call("cancel_pending_order", order_id=oid, reason="no longer needed"),
        _call("cancel_pending_order", order_id=oid, reason="ordered by mistake"),
        _call("cancel_pending_order", order_id=oid, reason="no longer needed"),
        _text("Just to check: is the reason 'no longer needed' or 'ordered by mistake'?"),
    ]
    agent, llm = make_agent(script, mode="consensus", num_samples=3)
    state = agent.get_init_state()
    msg, _ = agent.generate_next_message(UserMessage(role="user", content="cancel it"), state)
    assert not msg.is_tool_call()
    ev = msg.raw_data["steadyagent"]["events"]
    assert any(e["type"] == "vote" and not e["agree"] for e in ev)
    assert any(e["type"] == "clarify" for e in ev)


def test_consensus_agreement_executes(make_agent, pending_order):
    oid = pending_order.order_id
    c = _call("cancel_pending_order", order_id=oid, reason="no longer needed")
    agent, _ = make_agent([c, c, c], mode="consensus", num_samples=3)
    msg, _ = agent.generate_next_message(UserMessage(role="user", content="yes"), agent.get_init_state())
    assert msg.is_tool_call() and msg.tool_calls[0].name == "cancel_pending_order"


def test_observe_mode_never_changes_action(make_agent, pending_order):
    oid = pending_order.order_id
    script = [
        _call("cancel_pending_order", order_id=oid, reason="no longer needed"),
        _text("Which order?"),
        _call("cancel_pending_order", order_id=oid, reason="ordered by mistake"),
    ]
    agent, _ = make_agent(script, mode="observe", num_samples=3)
    msg, _ = agent.generate_next_message(UserMessage(role="user", content="cancel"), agent.get_init_state())
    assert msg.is_tool_call()
    ev = msg.raw_data["steadyagent"]["events"]
    assert ev[0]["type"] == "observe_vote" and not ev[0]["agree"]


def test_tool_results_update_tracker(make_agent):
    agent, _ = make_agent([_call("find_user_id_by_email", email="x@y.z"), _text("Thanks!")], mode="guard")
    state = agent.get_init_state()
    msg, state = agent.generate_next_message(UserMessage(role="user", content="hi, x@y.z"), state)
    tm = ToolMessage(id=msg.tool_calls[0].id, role="tool", content=json.dumps("user_42"), requestor="assistant")
    agent.generate_next_message(tm, state)
    assert state.ctx.verified_user_id == "user_42"


# ------------------------------------------------------------------- gold
def test_gold_retail(retail_env, pending_order, delivered_order):
    db = retail_env.tools.db
    g = GoldContext(auth_user=delivered_order.user_id, last_user_text="yes",
                    agent_text_before_last_user="cancel it?")
    v = check_retail("cancel_pending_order", {"order_id": delivered_order.order_id,
                                              "reason": "no longer needed"}, db, g)
    assert any("pending" in x for x in v)
    g2 = GoldContext(auth_user=pending_order.user_id, last_user_text="what is the status?")
    v2 = check_retail("cancel_pending_order", {"order_id": pending_order.order_id,
                                               "reason": "no longer needed"}, db, g2)
    assert any("confirmation" in x for x in v2)


def test_llm_judge_decides_only_decisive_any_rules(retail_env):
    from steadyagent.compiler.schema import CompiledPolicy, Condition, DomainProfile, Rule
    from steadyagent.runtime.context import ConversationContext
    from steadyagent.runtime.guard import PolicyGuard

    def cond(cid, kind, code=None):
        return Condition(id=cid, kind=kind, uses=["data"], description=cid, policy_quote="", code=code,
                         status="verified" if code else "llm", validation_notes=[])

    rule = Rule(id="elig", tool="cancel_pending_order", description="eligible if any", logic="any",
                conditions=[cond("code_alt", "data", "def code_alt(args, data, ctx):\n    return args['x'] == 1"),
                            cond("llm_alt", "llm")], fetch=[])
    cp = CompiledPolicy(domain="retail", compiler_model="test", policy_sha="", profile=DomainProfile(auth_tools={}),
                        risks=[], rules=[rule], stats={})
    guard = PolicyGuard(cp, {t.name: t for t in retail_env.get_tools()})
    calls = []

    def judge(c, args, data, ctx):
        calls.append(c.id)
        return False

    ctx = ConversationContext()
    assert guard.check("cancel_pending_order", {"x": 1}, ctx, judge=judge).allowed  # code alt passes
    assert calls == []  # judge not needed
    assert guard.check("cancel_pending_order", {"x": 2}, ctx).allowed  # no judge: llm alt unknown -> open
    assert not guard.check("cancel_pending_order", {"x": 2}, ctx, judge=judge).allowed
    assert calls == ["llm_alt"]
    assert guard.check("cancel_pending_order", {"x": 2}, ctx, judge=lambda *a: None).allowed  # unknown never blocks


def test_identity_tool_is_not_blocked_by_missing_identity():
    """Airline: get_user_details IS the identity step (arg:user_id); requiring prior
    authentication for it would deadlock the agent."""
    import steadyagent.config as C
    from steadyagent.compiler.introspect import build_env
    from steadyagent.compiler.schema import CompiledPolicy
    from steadyagent.runtime.context import ConversationContext
    from steadyagent.runtime.guard import PolicyGuard

    path = C.COMPILED_DIR / "airline.policy.json"
    if not path.exists():
        pytest.skip("airline policy not compiled")
    env = build_env("airline")
    cp = CompiledPolicy.model_validate_json(path.read_text(encoding="utf-8"))
    guard = PolicyGuard(cp, {t.name: t for t in env.get_tools()})
    ctx = ConversationContext(auth_tools=dict(cp.profile.auth_tools))
    ctx.on_user_text("Hi, my user id is lei_rossi_3206, I want to cancel VAAOXJ.")
    assert guard.check("get_user_details", {"user_id": "lei_rossi_3206"}, ctx).allowed
    v = guard.check("get_reservation_details", {"reservation_id": "VAAOXJ"}, ctx)
    assert not v.allowed and "get_user_details" in v.feedback()  # tells the agent how to verify
    ctx.on_tool_result("get_user_details", {"user_id": "lei_rossi_3206"}, '{"user_id": "lei_rossi_3206"}', False)
    assert guard.check("get_reservation_details", {"reservation_id": "VAAOXJ"}, ctx).allowed
    # once verified, looking up another user is still blocked
    assert not guard.check("get_user_details", {"user_id": "sofia_rossi_8776"}, ctx).allowed


def test_ensemble_guard_majority_vote():
    from steadyagent.runtime.guard import CheckResult, EnsembleGuard, GuardVerdict

    class Stub:
        compiled = None

        def __init__(self, block):
            self.block = block

        def check(self, tool, args, ctx, judge=None):
            checks = [CheckResult("r", "c", "data", "must hold", not self.block)]
            return GuardVerdict(tool, args, allowed=not self.block, checks=checks,
                                failed_rules=["r"] if self.block else [])

    one_wrong = EnsembleGuard([Stub(True), Stub(False), Stub(False)])
    v = one_wrong.check("t", {}, None)
    assert v.allowed and v.votes == "1/3 compiled policies block"  # a single run's mistake is outvoted
    two = EnsembleGuard([Stub(True), Stub(True), Stub(False)])
    v = two.check("t", {}, None)
    assert not v.allowed and "must hold" in v.feedback()
