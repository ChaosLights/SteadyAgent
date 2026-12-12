"""Runtime judge for "llm"-kind policy conditions (things code cannot decide, e.g.
"the stated reason is covered by the travel insurance").

The guard calls it only when the condition decides the outcome (an "any" rule
whose code alternatives all failed), so it costs one small Haiku call in rare
cases. It answers holds / violated / unknown; "unknown" never blocks."""

from __future__ import annotations

import json
from typing import Literal, Optional

from pydantic import BaseModel, Field

from steadyagent.compiler.schema import Condition
from steadyagent.config import DEFAULT_COMPILER_MODEL
from steadyagent.llm import UsageMeter, structured_call
from steadyagent.runtime.context import ConversationContext

SYSTEM = """\
You check one precondition of a customer-service policy before an action runs.
Decide from the records and the conversation only. Answer "violated" only if they
clearly show the condition is false; "holds" if they show it is true; otherwise
"unknown"."""


class JudgeOut(BaseModel):
    reason: str = Field(description="one or two sentences")
    verdict: Literal["holds", "violated", "unknown"]


def _clip(obj, n: int = 6000) -> str:
    s = json.dumps(obj, default=str)
    return s if len(s) <= n else s[:n] + " ...(truncated)"


def make_judge(meter: Optional[UsageMeter] = None, model: str = DEFAULT_COMPILER_MODEL, log: Optional[list] = None):
    def judge(cond: Condition, args: dict, data: dict, ctx: ConversationContext) -> Optional[bool]:
        convo = [f"user: {t}" for t in ctx.user_texts[-8:]]
        if ctx.last_agent_text_before_user:
            convo.append(f"(agent message the user last answered): {ctx.last_agent_text_before_user}")
        user = (f"<condition>{cond.description}\nPolicy: {cond.policy_quote}</condition>\n"
                f"<action>{_clip(args, 2000)}</action>\n<records>{_clip(data)}</records>\n"
                f"<conversation>\n" + "\n".join(convo) + "\n</conversation>")
        try:
            out = structured_call(JudgeOut, SYSTEM, user, model=model, max_tokens=400, meter=meter,
                                  purpose="guard_llm_judge", thinking={"type": "disabled"})
        except Exception as e:  # judge failure never blocks
            if log is not None:
                log.append({"condition": cond.id, "verdict": "error", "reason": str(e)[:200]})
            return None
        if log is not None:
            log.append({"condition": cond.id, "verdict": out.verdict, "reason": out.reason})
        return {"holds": True, "violated": False}.get(out.verdict)

    return judge
