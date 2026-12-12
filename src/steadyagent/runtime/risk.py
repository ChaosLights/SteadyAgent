"""Risk tiers: static tier per tool (compiled from tool descriptions) plus
session-level escalation.

Escalation rules (proposal, Sec. 2):
  * repeating an identical state-changing call that already executed -> high
  * a second state change to the same object in one session        -> high
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from steadyagent.compiler.schema import CompiledPolicy
from steadyagent.runtime.consensus import normalize_call
from steadyagent.runtime.context import ConversationContext

ORDER = {"low": 0, "medium": 1, "high": 2}
ID_HINTS = ("order_id", "reservation_id", "user_id", "booking_id", "account_id", "id")


@dataclass
class RiskAssessment:
    tool: str
    base_tier: str
    tier: str
    reason: str

    def as_dict(self) -> dict:
        return self.__dict__.copy()


def object_id(arguments: dict) -> Optional[str]:
    for k in ID_HINTS:
        if k in (arguments or {}) and isinstance(arguments[k], str):
            return f"{k}={arguments[k]}"
    return None


class RiskModel:
    def __init__(self, compiled: Optional[CompiledPolicy], fallback_write_tools: set[str] | None = None):
        self.compiled = compiled
        self.fallback_write_tools = fallback_write_tools or set()

    def base_tier(self, tool: str) -> str:
        if self.compiled is not None:
            r = self.compiled.risk_of(tool)
            if r is not None:
                return r.tier
        return "high" if tool in self.fallback_write_tools else "low"

    def changes_state(self, tool: str) -> bool:
        if self.compiled is not None:
            r = self.compiled.risk_of(tool)
            if r is not None:
                return r.changes_state
        return tool in self.fallback_write_tools

    def assess(self, tool: str, arguments: dict, ctx: ConversationContext) -> RiskAssessment:
        base = self.base_tier(tool)
        tier, reason = base, "static tier from tool description"
        if self.changes_state(tool):
            key = normalize_call(tool, arguments)
            same = [c for c in ctx.executed if c.ok and normalize_call(c.name, c.arguments) == key]
            if same:
                tier, reason = "high", "identical state change already executed in this session"
            else:
                oid = object_id(arguments)
                if oid is not None:
                    prior = [
                        c for c in ctx.executed
                        if c.ok and self.changes_state(c.name) and object_id(c.arguments) == oid
                    ]
                    if prior and ORDER[tier] < ORDER["high"]:
                        tier, reason = "high", f"repeated change to the same object ({oid})"
        return RiskAssessment(tool, base, tier, reason)
