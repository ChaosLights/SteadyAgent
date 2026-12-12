"""Data model of a compiled policy.

A policy compiles into rules. Each rule belongs to exactly one tool and combines
typed conditions with AND ("all") or OR ("any"). Several rules on the same tool
are ANDed, so a tool's guard is a conjunction of disjunctions (CNF), which is
enough to express e.g. airline cancellation eligibility ("any of: booked within
24h, airline cancelled, business class, insured with a covered reason").

Condition kinds:
  data          - checked on structured tool outputs (fetched records)
  conversation  - checked on tracked dialogue state (ctx: verified identity,
                  explicit "yes" ...)
  llm           - not code-checkable; left to the agent LLM (not enforced)

A condition may need both data and conversation facts; its kind is then the
primary source, and ``uses`` lists every source it reads.
"""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

ConditionKind = Literal["data", "conversation", "llm"]
RiskTier = Literal["low", "medium", "high"]


class Fetch(BaseModel):
    """Read-only tool call that provides a record for data conditions.

    ``args`` maps each parameter of the read tool to a Python expression over
    ``args`` (the guarded call's arguments), ``ctx`` and previously fetched
    ``data``. With ``foreach`` the read is repeated for each element ``item`` of
    the iterable expression and ``data[name]`` becomes a list.
    """

    name: str = Field(description="variable name in data, e.g. 'order'")
    tool: str = Field(description="read-only tool to call, e.g. 'get_order_details'")
    args: dict[str, str] = Field(
        default_factory=dict,
        description="param -> python expression, e.g. {'order_id': \"args['order_id']\"}",
    )
    foreach: Optional[str] = Field(
        default=None, description="optional iterable expression; element is bound to 'item'"
    )


class Condition(BaseModel):
    id: str
    kind: ConditionKind
    uses: list[Literal["data", "conversation"]] = Field(default_factory=list)
    description: str = Field(description="one sentence, shown to the agent when it fails")
    policy_quote: str = Field(default="", description="policy sentence this comes from")
    code: Optional[str] = Field(
        default=None, description="def <id>(args, data, ctx) -> bool ; None for llm kind"
    )
    status: Literal["verified", "unverified", "llm"] = "unverified"
    validation_notes: list[str] = Field(default_factory=list)


class Rule(BaseModel):
    id: str
    tool: str
    description: str
    logic: Literal["all", "any"] = "all"
    conditions: list[Condition]
    fetch: list[Fetch] = Field(default_factory=list)


class ToolRisk(BaseModel):
    tool: str
    changes_state: bool
    reversible: bool
    involves_money: bool
    tier: RiskTier
    rationale: str = ""


class DomainProfile(BaseModel):
    """Domain facts the runtime tracker needs (also compiled from the policy)."""

    auth_tools: dict[str, str] = Field(
        default_factory=dict,
        description="tool -> 'result' (returns the user id) or 'arg:<param>' (user id in args)",
    )
    notes: str = ""


class CompiledPolicy(BaseModel):
    domain: str
    compiler_model: str
    policy_sha: str
    profile: DomainProfile
    risks: list[ToolRisk]
    rules: list[Rule]
    stats: dict = Field(default_factory=dict)

    def rules_for(self, tool: str) -> list[Rule]:
        return [r for r in self.rules if r.tool == tool]

    def risk_of(self, tool: str) -> Optional[ToolRisk]:
        for r in self.risks:
            if r.tool == tool:
                return r
        return None
