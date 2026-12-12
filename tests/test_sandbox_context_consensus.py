import json

import pytest

from steadyagent.runtime.consensus import TEXT_KEY, normalize_call, proposal_key, vote
from steadyagent.runtime.context import ConversationContext, is_explicit_yes
from steadyagent.sandbox import UnsafeCode, compile_check, strictify, validate_check_source


# ------------------------------------------------------------------ sandbox
def test_sandbox_accepts_pure_check():
    fn = compile_check("def ok(args, data, ctx):\n    return data['o']['status'] == 'pending'")
    assert fn({}, {"o": {"status": "pending"}}, None) is True


@pytest.mark.parametrize("src", [
    "import os\ndef f(args, data, ctx):\n    return True",
    "def f(args, data, ctx):\n    return __import__('os')",
    "def f(args, data, ctx):\n    return open('x')",
    "def f(args, data, ctx):\n    return args.__class__",
    "def f(args, data, ctx):\n    while True:\n        pass",
    "def f(a, b, c):\n    return True",
    "def f(args, data, ctx):\n    return (lambda: 1)()",
])
def test_sandbox_rejects_unsafe(src):
    with pytest.raises(UnsafeCode):
        validate_check_source(src)


def test_strict_dict_reports_missing_field():
    fn = compile_check("def f(args, data, ctx):\n    return data['o']['state'] == 'x'")
    with pytest.raises(KeyError, match="missing field data.o.state"):
        fn({}, strictify({"o": {"status": "x"}}), None)


# ------------------------------------------------------------------ context
@pytest.mark.parametrize("text,yes", [
    ("Yes, please proceed.", True),
    ("yes", True),
    ("Sure, go ahead", True),
    ("No, don't do that", False),
    ("Wait, not yet", False),
    ("Can you tell me the status?", False),
    ("", False),
])
def test_explicit_yes(text, yes):
    assert is_explicit_yes(text) is yes


def test_context_tracks_auth_and_confirmation():
    ctx = ConversationContext(auth_tools={"find_user_id_by_email": "result"})
    ctx.on_user_text("Hi, I want to cancel an order")
    assert ctx.verified_user_id is None
    ctx.on_tool_result("find_user_id_by_email", {"email": "a@b.c"}, '"user_1"', False)
    assert ctx.verified_user_id == "user_1"
    ctx.on_agent_text("I will cancel order #W123 with reason 'no longer needed'. Confirm?")
    assert not ctx.user_confirmed  # the user has not answered yet
    ctx.on_user_text("Yes, please.")
    assert ctx.user_confirmed
    assert ctx.confirmation_mentions("#W123")
    assert not ctx.confirmation_mentions("#W999")


def test_failed_auth_does_not_verify():
    ctx = ConversationContext(auth_tools={"find_user_id_by_email": "result"})
    ctx.on_tool_result("find_user_id_by_email", {"email": "x"}, "Error: user not found", True)
    assert ctx.verified_user_id is None


# ---------------------------------------------------------------- consensus
def test_normalize_is_order_insensitive_and_pairs_lists():
    a = normalize_call("exchange", {"order_id": "#W1", "item_ids": ["1", "2"], "new_item_ids": ["10", "20"]})
    b = normalize_call("exchange", {"new_item_ids": ["20", "10"], "item_ids": ["2", "1"], "order_id": "#w1 "})
    c = normalize_call("exchange", {"order_id": "#W1", "item_ids": ["1", "2"], "new_item_ids": ["20", "10"]})
    assert a == b
    assert a != c  # different pairing is a different action


def test_free_text_arguments_are_ignored():
    a = normalize_call("transfer_to_human_agents", {"summary": "User wants a refund for a broken lamp quickly"})
    b = normalize_call("transfer_to_human_agents", {"summary": "The customer asks for a refund of the lamp now"})
    assert a == b


def test_vote_modes():
    assert vote(["a", "a", "a"]).agree
    assert not vote(["a", "a", "b"]).agree
    r = vote(["a", "a", "b"], "majority")
    assert r.agree and r.winner == "a"
    assert not vote(["a", "b", TEXT_KEY], "majority").agree


def test_proposal_key_text():
    class M:  # minimal stand-in for an AssistantMessage
        tool_calls = None
    assert proposal_key(M()) == TEXT_KEY


def test_mentions_use_aliases_from_tool_outputs():
    ctx = ConversationContext()
    order = {"order_id": "#W1", "items": [{"name": "Desk Lamp", "item_id": "8384507844", "product_id": "68"}]}
    user = {"user_id": "u1", "payment_methods": {"paypal_7644869": {"source": "paypal", "id": "paypal_7644869"},
                                                 "credit_card_1": {"source": "credit_card", "brand": "visa",
                                                                   "last_four": "9201", "id": "credit_card_1"}}}
    ctx.on_tool_result("get_order_details", {"order_id": "#W1"}, json.dumps(order), False)
    ctx.on_tool_result("get_user_details", {"user_id": "u1"}, json.dumps(user), False)
    ctx.on_user_text("Please refund it to my PayPal.")
    assert ctx.user_mentioned("paypal_7644869")
    assert not ctx.user_mentioned("credit_card_1")
    ctx.on_user_text("Actually use the visa ending 9201")
    assert ctx.user_mentioned("credit_card_1")
    ctx.on_agent_text("I will return the Desk Lamp from order #W1 to your PayPal. Proceed?")
    ctx.on_user_text("yes")
    assert ctx.confirmation_mentions("#W1", ["8384507844"], "paypal_7644869")
    assert not ctx.confirmation_mentions(["9999999999"])


def test_mentions_grounded_by_confirmation_and_records():
    ctx = ConversationContext()
    ctx.on_user_text("I want to fly from San Francisco to New York next month.")
    assert not ctx.user_mentioned("SFO", "JFK")
    ctx.on_agent_text("Just to check: search SFO to JFK on 2024-06-15?")
    ctx.on_user_text("Yes, that's correct.")
    assert ctx.user_mentioned("SFO", "JFK")  # the user said yes to a message listing them
    res = {"reservation_id": "M05KNL", "origin": "ATL", "destination": "PHL",
           "flights": [{"origin": "ATL", "destination": "ORD", "price": 120}],
           "passengers": [{"first_name": "Ivan", "dob": "1990-04-12"}]}
    ctx.on_tool_result("get_reservation_details", {"reservation_id": "M05KNL"}, json.dumps(res), False)
    assert ctx.user_mentioned("ORD", "1990-04-12", ["Ivan"])  # descriptive values from a retrieved record
    assert not ctx.user_mentioned("M05KNL")  # ids are choices: the user must say or confirm them
    assert not ctx.user_mentioned("120")  # numbers must still come from the user
    assert not ctx.user_mentioned("LAX")  # invented values are still caught


def test_name_to_id_map_gives_aliases():
    ctx = ConversationContext()
    ctx.on_tool_result("list_all_product_types", {}, json.dumps({"T-Shirt": "9523456873", "Desk Lamp": "6817146515"}), False)
    ctx.on_user_text("How many t-shirt options do you have?")
    assert ctx.user_mentioned("9523456873")
    assert not ctx.user_mentioned("6817146515")
