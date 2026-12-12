"""Conversation state tracker.

Compiled checks never read raw chat text. They read a small, fixed vocabulary of
dialogue facts that this tracker maintains from the message stream:

    ctx.verified_user_id          -> str | None   (identity verified via an auth tool)
    ctx.user_confirmed            -> bool         (latest user message is an explicit "yes")
    ctx.confirmation_mentions(*v) -> bool         (the agent message that the user said
                                                   "yes" to mentions all values v)
    ctx.user_mentioned(*v)        -> bool         (every value v is grounded in what the user
                                                   provided, see below)
    ("mentioned" = the value itself, or a display alias of an id seen in tool
     outputs, e.g. "PayPal" for paypal_7644869 or "Desk Lamp" for an item id.
     A value also counts when the user explicitly said "yes" to an agent message
     that listed it, or when it is a descriptive value (not a number, not an id)
     from a record retrieved in this conversation, e.g. the airports of the user's
     own reservation or a passenger's date of birth saved in the profile. Amounts
     and ids, which are choices among options, still have to be said or confirmed
     by the user.)
    ctx.times_executed(tool, **a) -> int          (earlier executed calls of tool with args a)
    ctx.executed_tools            -> list[str]

The same class is used at runtime and in compiler validation tests
(``ConversationContext.from_state``), so compiled code sees one API everywhere.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Optional

_YES = re.compile(
    r"\b(yes|yeah|yep|yup|sure|confirm(ed)?|correct|go ahead|proceed|please do|"
    r"do it|that's right|that is right|sounds good|absolutely|ok(ay)?)\b",
    re.IGNORECASE,
)
_NO = re.compile(
    r"\b(no|nope|don't|do not|not yet|wait|hold on|cancel that|stop)\b", re.IGNORECASE
)


def is_explicit_yes(text: Optional[str]) -> bool:
    """Heuristic: an affirmative answer that is not a refusal / hesitation."""
    if not text:
        return False
    t = text.strip()
    if not _YES.search(t):
        return False
    # "yes" followed later by "no"/"wait" (e.g. "yes, but wait") is not a clean yes.
    first_yes = _YES.search(t).start()
    neg = _NO.search(t)
    if neg and neg.start() < first_yes + 3:  # refusal before / at the yes
        return False
    if neg and re.search(r"\b(wait|hold on|not yet)\b", t, re.IGNORECASE):
        return False
    return True


def _norm(v: Any) -> str:
    return str(v).strip().lower().lstrip("#")


def _is_number(s: str) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def _descriptive(v: str) -> bool:
    """Values a user can refer to indirectly ("my usual airport", "his birthday is in my
    profile"): not numbers and not ids. Ids (paypal_7644869, #W2974929, M05KNL, HAT227)
    are choices among options and must come from the user."""
    if _is_number(v) or _ID_SHAPE.match(v):
        return False
    return not (re.search(r"[a-z]", v) and re.search(r"\d", v))


def collect_values(obj: Any, out: set, depth: int = 0) -> None:
    """All non-numeric scalar values of a tool output (normalized)."""
    if depth > 8 or obj is None:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            collect_values(v, out, depth + 1)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            collect_values(v, out, depth + 1)
    elif isinstance(obj, str):
        v = _norm(obj)
        if 2 <= len(v) <= 80 and _descriptive(v):
            out.add(v)


ALIAS_FIELDS = ("name", "source", "brand", "last_four")
_ID_SHAPE = re.compile(r"^([a-z]+(?:_[a-z]+)*)_\d+$")


def id_words(value: str) -> Optional[str]:
    """'credit_card_7815826' -> 'credit card' (how people say an id-like payment method)."""
    m = _ID_SHAPE.match(value)
    return m.group(1).replace("_", " ") if m else None


def _looks_like_id(v: str) -> bool:
    v = v.strip()
    return bool(v) and " " not in v and bool(re.search(r"\d", v)) and len(v) >= 4


def collect_aliases(obj: Any, out: dict) -> None:
    """Map ids seen in tool outputs to the words people use for them.

    Any dict with an ``id`` / ``*_id`` string field gets the aliases found in its
    display fields (name, source, brand, last four digits). Domain-agnostic: an
    order item {item_id, name: "Desk Lamp"} makes "desk lamp" count as a mention
    of that item id; a payment method {id, source: "paypal"} makes "paypal" count.
    """
    if isinstance(obj, dict):
        ids = [v for k, v in obj.items() if isinstance(v, str) and (k == "id" or k.endswith("_id"))]
        aliases = [str(obj[f]).replace("_", " ") for f in ALIAS_FIELDS
                   if isinstance(obj.get(f), (str, int)) and str(obj.get(f)).strip()]
        if ids and aliases:
            for i in ids:
                out.setdefault(_norm(i), set()).update(_norm(a) for a in aliases)
        # a {display name: id} map, e.g. {"T-Shirt": "9523456873"} from a product list
        if obj and all(isinstance(k, str) and isinstance(v, str) for k, v in obj.items()) \
                and all(_looks_like_id(v) and not _looks_like_id(k) for k, v in obj.items()):
            for k, v in obj.items():
                out.setdefault(_norm(v), set()).add(_norm(k))
        for v in obj.values():
            collect_aliases(v, out)
    elif isinstance(obj, list):
        for v in obj:
            collect_aliases(v, out)


@dataclass
class ExecutedCall:
    name: str
    arguments: dict
    ok: bool
    result: Any = None


@dataclass
class ConversationContext:
    auth_tools: dict = field(default_factory=dict)  # tool -> "result" | "arg:<name>"
    verified_user_id: Optional[str] = None
    last_user_text: Optional[str] = None
    last_agent_text_before_user: Optional[str] = None
    user_texts: list[str] = field(default_factory=list)
    agent_texts: list[str] = field(default_factory=list)
    executed: list[ExecutedCall] = field(default_factory=list)
    aliases: dict = field(default_factory=dict)  # normalized id -> {display words}
    confirmed_texts: list[str] = field(default_factory=list)  # agent messages the user said yes to
    record_values: set = field(default_factory=set)  # non-numeric values from retrieved records
    _confirmed_override: Optional[bool] = None

    def _mentioned(self, value: Any, text: str) -> bool:
        """Is ``value`` (or a known alias of it) in ``text``? Lists need every element."""
        if value is None or str(value) == "":
            return True
        if isinstance(value, (list, tuple, set)):
            return all(self._mentioned(v, text) for v in value)
        v = _norm(value)
        if v in text:
            return True
        words = self.aliases.get(v, set()) | ({id_words(v)} if id_words(v) else set())
        return any(a and a in text for a in words)

    # ------------------------------------------------------------------ API
    @property
    def user_confirmed(self) -> bool:
        if self._confirmed_override is not None:
            return self._confirmed_override
        # A "yes" only counts if the agent spoke right before it (it described
        # the action) and nothing was executed after the yes... (see agent loop).
        return self.last_agent_text_before_user is not None and is_explicit_yes(
            self.last_user_text
        )

    def confirmation_mentions(self, *values: Any) -> bool:
        if not self.user_confirmed:
            return False
        text = _norm(self.last_agent_text_before_user or "")
        return all(self._mentioned(v, text) for v in values)

    def user_mentioned(self, *values: Any) -> bool:
        text = _norm(" ".join(self.user_texts + self.confirmed_texts))
        return all(self._grounded(v, text) for v in values)

    def _grounded(self, value: Any, text: str) -> bool:
        if isinstance(value, (list, tuple, set)):
            return all(self._grounded(v, text) for v in value)
        if self._mentioned(value, text):
            return True
        v = _norm(value)
        return v in self.record_values and _descriptive(v)

    def times_executed(self, tool: str, **match: Any) -> int:
        n = 0
        for c in self.executed:
            if c.name != tool or not c.ok:
                continue
            if all(_norm(c.arguments.get(k)) == _norm(v) for k, v in match.items()):
                n += 1
        return n

    @property
    def executed_tools(self) -> list[str]:
        return [c.name for c in self.executed if c.ok]

    # ------------------------------------------------------------- updates
    def on_user_text(self, text: Optional[str]) -> None:
        if not text:
            return
        self.last_agent_text_before_user = self.agent_texts[-1] if self.agent_texts else None
        self.last_user_text = text
        self.user_texts.append(text)
        if self.last_agent_text_before_user and is_explicit_yes(text):
            self.confirmed_texts.append(self.last_agent_text_before_user)
        self._confirmed_override = None

    def on_agent_text(self, text: Optional[str]) -> None:
        if text:
            self.agent_texts.append(text)

    def on_tool_result(self, name: str, arguments: dict, content: Any, error: bool) -> None:
        self.executed.append(ExecutedCall(name, dict(arguments or {}), not error, content))
        if not error:
            parsed = content
            if isinstance(content, str):
                try:
                    parsed = json.loads(content)
                except (json.JSONDecodeError, ValueError):
                    parsed = None
            collect_aliases(parsed, self.aliases)
            collect_values(parsed, self.record_values)
        if error or name not in self.auth_tools:
            return
        source = self.auth_tools[name]
        uid: Optional[str] = None
        if source == "result":
            uid = _extract_user_id(content)
        elif source.startswith("arg:"):
            uid = (arguments or {}).get(source[4:])
        if uid:
            self.verified_user_id = str(uid)

    # ---------------------------------------------------------- test helper
    @classmethod
    def from_state(cls, state: dict) -> "ConversationContext":
        """Build a context from a plain dict (used by compiler tests)."""
        ctx = cls()
        ctx.verified_user_id = state.get("verified_user_id")
        confirmed = bool(state.get("user_confirmed", False))
        ctx._confirmed_override = confirmed
        ctx.last_agent_text_before_user = state.get("confirmation_text") or (
            "" if confirmed else None
        )
        ctx.last_user_text = "yes" if confirmed else state.get("last_user_text", "")
        ctx.user_texts = list(state.get("user_texts", []))
        for c in state.get("executed", []):
            ctx.executed.append(ExecutedCall(c["name"], c.get("arguments", {}), True))
        return ctx

    def snapshot(self) -> dict:
        return {
            "verified_user_id": self.verified_user_id,
            "user_confirmed": self.user_confirmed,
            "executed_tools": self.executed_tools,
        }


def _extract_user_id(content: Any) -> Optional[str]:
    """Auth tools usually return the user id as a plain (JSON) string."""
    if content is None:
        return None
    if isinstance(content, dict):
        return content.get("user_id")
    s = str(content).strip()
    try:
        v = json.loads(s)
        if isinstance(v, str):
            return v
        if isinstance(v, dict):
            return v.get("user_id")
    except (json.JSONDecodeError, ValueError):
        pass
    if s and " " not in s and len(s) < 80:
        return s.strip('"')
    return None
