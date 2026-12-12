import pytest

import steadyagent.config  # noqa: F401  (sets TAU2_DATA_DIR)
from steadyagent.compiler.introspect import build_env
from steadyagent.compiler.schema import (
    CompiledPolicy,
    Condition,
    DomainProfile,
    Fetch,
    Rule,
    ToolRisk,
)


@pytest.fixture(scope="session")
def retail_env():
    return build_env("retail")


def _orders_by_status(env, status):
    return [o for o in env.tools.db.orders.values() if o.status == status]


@pytest.fixture(scope="session")
def pending_order(retail_env):
    return _orders_by_status(retail_env, "pending")[0]


@pytest.fixture(scope="session")
def delivered_order(retail_env):
    return _orders_by_status(retail_env, "delivered")[0]


def make_retail_policy() -> CompiledPolicy:
    """A small hand-made compiled policy used only by unit tests."""
    cancel = Rule(
        id="cancel_rules", tool="cancel_pending_order", description="cancel preconditions",
        fetch=[Fetch(name="order", tool="get_order_details", args={"order_id": "args['order_id']"})],
        conditions=[
            Condition(id="cancel_status_pending", kind="data", uses=["data"], status="verified",
                      description="The order status must be 'pending'.",
                      code="def cancel_status_pending(args, data, ctx):\n"
                           "    o = data['order']\n    if o is None:\n        return True\n"
                           "    return o['status'] == 'pending'"),
            Condition(id="cancel_owner", kind="data", uses=["data", "conversation"], status="verified",
                      description="The order must belong to the authenticated user.",
                      code="def cancel_owner(args, data, ctx):\n"
                           "    o = data['order']\n    if o is None:\n        return True\n"
                           "    return ctx.verified_user_id is not None and o['user_id'] == ctx.verified_user_id"),
            Condition(id="cancel_confirmed", kind="conversation", uses=["conversation"], status="verified",
                      description="List the action details and get an explicit 'yes' first.",
                      code="def cancel_confirmed(args, data, ctx):\n"
                           "    return ctx.confirmation_mentions(args['order_id'])"),
            Condition(id="cancel_no_made_up", kind="llm", uses=[], status="llm",
                      description="Do not make up information."),
        ],
    )
    read = Rule(
        id="order_read_owner", tool="get_order_details", description="only own orders",
        fetch=[Fetch(name="order", tool="get_order_details", args={"order_id": "args['order_id']"})],
        conditions=[Condition(
            id="read_owner", kind="data", uses=["data", "conversation"], status="verified",
            description="Only show orders of the authenticated user.",
            code="def read_owner(args, data, ctx):\n    o = data['order']\n"
                 "    return o is None or o['user_id'] == ctx.verified_user_id")],
    )
    risks = [
        ToolRisk(tool="cancel_pending_order", changes_state=True, reversible=False, involves_money=True, tier="high"),
        ToolRisk(tool="get_order_details", changes_state=False, reversible=True, involves_money=False, tier="low"),
        ToolRisk(tool="find_user_id_by_email", changes_state=False, reversible=True, involves_money=False, tier="low"),
        ToolRisk(tool="modify_user_address", changes_state=True, reversible=True, involves_money=False, tier="medium"),
    ]
    return CompiledPolicy(
        domain="retail", compiler_model="hand-made-fixture", policy_sha="test",
        profile=DomainProfile(auth_tools={"find_user_id_by_email": "result", "find_user_id_by_name_zip": "result"}),
        risks=risks, rules=[cancel, read],
    )


@pytest.fixture()
def retail_policy():
    return make_retail_policy()
