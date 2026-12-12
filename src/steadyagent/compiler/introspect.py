"""Read what the compiler needs from a tau2 domain: policy, tool specs, records."""

from __future__ import annotations

import hashlib
import json
from typing import Any

import steadyagent.config  # noqa: F401  (sets TAU2_DATA_DIR)


def build_env(domain: str):
    from tau2.registry import registry

    return registry.get_env_constructor(domain)()


def policy_sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def tool_specs(env) -> list[dict]:
    """Name, description, parameters and return schema of every agent tool."""
    specs = []
    for t in env.get_tools():
        schema = t.openai_schema["function"]
        try:
            returns = t.returns.model_json_schema()
        except Exception:
            returns = {}
        specs.append({
            "name": t.name,
            "description": schema.get("description", ""),
            "parameters": schema.get("parameters", {}),
            "returns": _compact_schema(returns),
        })
    return specs


def _compact_schema(schema: dict) -> dict:
    """Drop titles/descriptions noise but keep structure + field descriptions."""
    if not isinstance(schema, dict):
        return schema
    out = {}
    for k, v in schema.items():
        if k == "title":
            continue
        if isinstance(v, dict):
            out[k] = _compact_schema(v)
        elif isinstance(v, list):
            out[k] = [_compact_schema(x) if isinstance(x, dict) else x for x in v]
        else:
            out[k] = v
    return out


def tool_types(env) -> dict[str, str]:
    """Ground-truth READ/WRITE labels from tau2 (evaluation only, never shown to the compiler)."""
    from tau2.environment.toolkit import TOOL_TYPE_ATTR

    out = {}
    for name, fn in env.tools.tools.items():
        tt = getattr(fn, TOOL_TYPE_ATTR, None)
        out[name] = getattr(tt, "value", str(tt))
    return out


def _trim(v: Any, depth: int = 0) -> Any:
    if isinstance(v, dict):
        items = list(v.items())
        # dicts keyed by ids/dates (many similar values) are cut to 3 entries
        if len(items) > 6 and all(isinstance(x, dict) for _, x in items):
            items = items[:3]
        return {k: _trim(x, depth + 1) for k, x in items}
    if isinstance(v, list):
        return [_trim(x, depth + 1) for x in v[:3]]
    return v


def sample_records(env, per_collection: int = 4) -> dict[str, list]:
    """A few real records from each DB collection, with variety in 'status'."""
    db = env.tools.db.model_dump(mode="json")
    out: dict[str, list] = {}
    for coll, entries in db.items():
        if not isinstance(entries, dict) or not entries:
            continue
        values = list(entries.values())
        chosen, seen_status = [], set()
        for rec in values:
            st = rec.get("status") if isinstance(rec, dict) else None
            if st is not None and st not in seen_status:
                chosen.append(rec)
                seen_status.add(st)
            if len(chosen) >= per_collection + 3:
                break
        for rec in values:
            if len(chosen) >= max(per_collection, len(seen_status)):
                break
            if rec not in chosen:
                chosen.append(rec)
        out[coll] = [_trim(r) for r in chosen]
    return out


def linked_samples(env) -> dict[str, Any]:
    """One user plus the records that belong to them (consistent ids for tests)."""
    db = env.tools.db.model_dump(mode="json")
    users = db.get("users") or {}
    if not users:
        return {}
    # pick a user with the most linked records
    def n_links(u):
        return len(u.get("orders", []) or u.get("reservations", []) or [])
    user = max(list(users.values())[:200], key=n_links)
    linked = {"user": _trim(user)}
    for key, coll in (("orders", "orders"), ("reservations", "reservations")):
        ids = user.get(key) or []
        recs = [db.get(coll, {}).get(i) for i in ids[:5]]
        recs = [_trim(r) for r in recs if r]
        if recs:
            linked[coll] = recs
    return linked


def dumps(obj: Any, limit: int = 20000) -> str:
    s = json.dumps(obj, ensure_ascii=False, indent=1, default=str)
    return s if len(s) <= limit else s[:limit] + "\n...<truncated>"
