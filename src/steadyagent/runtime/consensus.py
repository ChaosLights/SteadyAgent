"""Risk-based consensus: compare N independently sampled next actions.

Each proposal is normalized to a key (tool name + canonical arguments, or TEXT
when the model would talk instead of act). Agreement means "execute";
disagreement is an uncertainty signal that triggers a clarification question.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Literal, Optional

TEXT_KEY = "TEXT(reply to user)"
FREE_TEXT_MIN_WORDS = 6  # string args with >= this many words are free text (ignored)


def _canon(v: Any) -> Any:
    if isinstance(v, str):
        s = v.strip().lower()
        return s
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float)):
        return round(float(v), 2)
    if isinstance(v, dict):
        return {k: _canon(v[k]) for k in sorted(v)}
    if isinstance(v, (list, tuple)):
        items = [_canon(x) for x in v]
        try:
            return sorted(items, key=lambda x: json.dumps(x, sort_keys=True))
        except TypeError:
            return items
    return str(v)


def normalize_args(arguments: dict) -> dict:
    args = dict(arguments or {})
    out: dict[str, Any] = {}
    # Parallel lists (e.g. item_ids / new_item_ids) must be sorted jointly.
    list_keys = [k for k, v in args.items() if isinstance(v, list)]
    lengths = {len(args[k]) for k in list_keys}
    if len(list_keys) >= 2 and len(lengths) == 1:
        rows = sorted(zip(*[[json.dumps(_canon(x), sort_keys=True) for x in args[k]] for k in list_keys]))
        for i, k in enumerate(list_keys):
            out[k] = [json.loads(r[i]) for r in rows]
    for k in sorted(args):
        if k in out:
            continue
        v = args[k]
        if isinstance(v, str) and len(v.split()) >= FREE_TEXT_MIN_WORDS:
            continue  # free text (summaries, notes) does not change the action
        out[k] = _canon(v)
    return dict(sorted(out.items()))


def normalize_call(name: str, arguments: dict) -> str:
    return f"{name}({json.dumps(normalize_args(arguments), sort_keys=True)})"


def proposal_key(message) -> str:
    """Key for a tau2 AssistantMessage proposal."""
    calls = getattr(message, "tool_calls", None) or []
    if not calls:
        return TEXT_KEY
    return " + ".join(normalize_call(c.name, c.arguments) for c in calls)


@dataclass
class VoteResult:
    keys: list[str]
    counts: dict[str, int]
    winner: Optional[str]
    agree: bool
    mode: str
    proposals_text: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "keys": self.keys,
            "counts": self.counts,
            "winner": self.winner,
            "agree": self.agree,
            "mode": self.mode,
        }


def vote(keys: list[str], mode: Literal["unanimous", "majority"] = "unanimous") -> VoteResult:
    counts = Counter(keys)
    top, top_n = counts.most_common(1)[0]
    if mode == "unanimous":
        agree = len(counts) == 1
    else:
        agree = top_n * 2 > len(keys)
    return VoteResult(keys=keys, counts=dict(counts), winner=top if agree else None, agree=agree, mode=mode)


CLARIFY_INSTRUCTION = (
    "Before a high-impact action you produced several different candidate next steps:\n{options}\n"
    "They do not agree, so you are not sure what the user wants. Do NOT call any tool now. "
    "Ask the user ONE short, specific question that resolves the difference (for example which "
    "order/item/payment method they mean). Do not mention 'candidates' or internal checks."
)


def describe_options(counts: dict[str, int]) -> str:
    return "\n".join(f"- {k}  (x{n})" for k, n in counts.items())
