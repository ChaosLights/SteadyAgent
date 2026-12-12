import json

from steadyagent.compiler.compile import PatchOut, PolicyCompiler, CaseOut, CtxState, _apply_patch, risk_tier, RiskOut
from steadyagent.eval.metrics import pass_hat_k, wilson


def test_pass_hat_k():
    assert pass_hat_k(4, 4, 4) == 1.0
    assert pass_hat_k(4, 3, 4) == 0.0
    assert abs(pass_hat_k(4, 2, 1) - 0.5) < 1e-9
    assert abs(pass_hat_k(4, 3, 2) - 0.5) < 1e-9  # C(3,2)/C(4,2) = 3/6


def test_wilson_bounds():
    lo, hi = wilson(5, 50)
    assert 0 <= lo < 0.1 < hi <= 1


def test_risk_tier():
    assert risk_tier(RiskOut(tool="a", changes_state=False, reversible=True, involves_money=False, rationale="")) == "low"
    assert risk_tier(RiskOut(tool="a", changes_state=True, reversible=True, involves_money=False, rationale="")) == "medium"
    assert risk_tier(RiskOut(tool="a", changes_state=True, reversible=True, involves_money=True, rationale="")) == "high"


def test_apply_patch_paths():
    data = {"order": {"status": "pending", "items": [{"price": 1.0}]}}
    assert _apply_patch(data, PatchOut(fetch_name="order", path="items.0.price", value_json="5"))
    assert data["order"]["items"][0]["price"] == 5
    assert not _apply_patch(data, PatchOut(fetch_name="order", path="nope", value_json="1"))


def test_validator_marks_good_and_bad_checks(retail_env, retail_policy, delivered_order, pending_order):
    """The automatic validator (stage E) without any LLM call."""
    comp = PolicyCompiler.__new__(PolicyCompiler)  # skip __init__ (no API needed)
    comp.domain, comp.model = "retail", "test"
    comp.tools = {t.name: t for t in retail_env.get_tools()}
    rules = [r for r in retail_policy.rules if r.tool == "cancel_pending_order"]
    for r in rules:
        for c in r.conditions:
            if c.kind != "llm":
                c.status = "unverified"
    # break one check: wrong field name -> field-existence failure
    rules[0].conditions[0].code = ("def cancel_status_pending(args, data, ctx):\n"
                                   "    return data['order']['state'] == 'pending'")
    def t(name, cid, oid, expect, uid, confirmed=True):
        return CaseOut(name=name, condition_id=cid, args_json=json.dumps({"order_id": oid, "reason": "no longer needed"}),
                       ctx=CtxState(verified_user_id=uid, user_confirmed=confirmed,
                                    confirmation_text=f"cancel {oid}?", user_texts=[]),
                       patches=[], expect=expect)
    tests = [
        t("p1", "cancel_status_pending", pending_order.order_id, "pass", pending_order.user_id),
        t("b1", "cancel_owner", pending_order.order_id, "block", "other_user"),
        t("p2", "cancel_owner", pending_order.order_id, "pass", pending_order.user_id),
        t("b2", "cancel_confirmed", pending_order.order_id, "block", pending_order.user_id, confirmed=False),
        t("p3", "cancel_confirmed", pending_order.order_id, "pass", pending_order.user_id),
    ]
    failures = comp.validate(rules, tests)
    status = {c.id: c.status for c in rules[0].conditions}
    assert status["cancel_status_pending"] == "unverified"
    assert "cancel_status_pending" in failures
    assert status["cancel_owner"] == "verified"
    assert status["cancel_confirmed"] == "verified"
    assert status["cancel_no_made_up"] == "llm"
