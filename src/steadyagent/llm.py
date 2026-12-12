"""Thin LLM helpers.

* Runtime calls (agent proposals, consensus samples, clarification questions) go
  through tau2's ``generate`` (LiteLLM), exactly like the official baseline agent.
* Offline compiler calls use the official Anthropic SDK with structured outputs.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from typing import Optional, Type, TypeVar

from pydantic import BaseModel

from steadyagent.config import (
    DEFAULT_COMPILER_MODEL,
    cost_from_usage,
    register_litellm_prices,
)

register_litellm_prices()

T = TypeVar("T", bound=BaseModel)


@dataclass
class UsageMeter:
    """Accumulates tokens / cost / latency over many LLM calls."""

    calls: int = 0
    prompt_tokens: int = 0          # total input, cached parts included
    completion_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    cost: float = 0.0
    seconds: float = 0.0
    by_purpose: dict = field(default_factory=dict)

    def add(self, model: str, prompt: int, completion: int, seconds: float, purpose: str,
            cache_read: int = 0, cache_write: int = 0):
        c = cost_from_usage(model, prompt, completion, cache_read, cache_write)
        self.calls += 1
        self.prompt_tokens += prompt
        self.completion_tokens += completion
        self.cache_read_tokens += cache_read
        self.cache_write_tokens += cache_write
        self.cost += c
        self.seconds += seconds
        p = self.by_purpose.setdefault(purpose, {"calls": 0, "cost": 0.0, "seconds": 0.0})
        p["calls"] += 1
        p["cost"] += c
        p["seconds"] += seconds

    def as_dict(self) -> dict:
        return {
            "calls": self.calls,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "cache_read_tokens": self.cache_read_tokens,
            "cache_write_tokens": self.cache_write_tokens,
            "cost": round(self.cost, 6),
            "seconds": round(self.seconds, 3),
            "by_purpose": self.by_purpose,
        }


# --------------------------------------------------------------------------- #
# Runtime (LiteLLM through tau2)
# --------------------------------------------------------------------------- #


def runtime_generate(
    model: str,
    messages: list,
    tools: Optional[list] = None,
    tool_choice: Optional[str] = None,
    meter: Optional[UsageMeter] = None,
    purpose: str = "agent",
    **llm_args,
):
    """Call the agent LLM once and record usage. Returns a tau2 AssistantMessage."""
    from tau2.utils.llm_utils import generate

    start = time.perf_counter()
    msg = generate(
        model=model,
        messages=messages,
        tools=tools,
        tool_choice=tool_choice,
        call_name=f"steadyagent_{purpose}",
        **llm_args,
    )
    elapsed = time.perf_counter() - start
    if meter is not None:
        usage = msg.usage or {}
        meter.add(
            model,
            int(usage.get("prompt_tokens") or 0),
            int(usage.get("completion_tokens") or 0),
            elapsed,
            purpose,
            cache_read=int(usage.get("cache_read_tokens") or 0),
            cache_write=int(usage.get("cache_write_tokens") or 0),
        )
    return msg


def track_cache_usage() -> None:
    """tau2 keeps only prompt/completion tokens in ``message.usage``. Add the
    prompt-cache counts so cost can be computed at cache prices. Only the usage
    dict changes; requests and model outputs are untouched."""
    import tau2.utils.llm_utils as lu

    if getattr(lu.get_response_usage, "_steadyagent", False):
        return
    base = lu.get_response_usage

    def get_response_usage(response):
        out = base(response)
        usage = response.get("usage")
        if out is None or usage is None:
            return out
        out["cache_read_tokens"] = int(getattr(usage, "cache_read_input_tokens", 0) or 0)
        out["cache_write_tokens"] = int(getattr(usage, "cache_creation_input_tokens", 0) or 0)
        return out

    get_response_usage._steadyagent = True
    lu.get_response_usage = get_response_usage


# --------------------------------------------------------------------------- #
# Offline compiler (Anthropic SDK, structured outputs)
# --------------------------------------------------------------------------- #

_client = None


def _anthropic_client():
    global _client
    if _client is None:
        import anthropic

        _client = anthropic.Anthropic(max_retries=4)
    return _client


def structured_call(
    output_model: Type[T],
    system: str,
    user: str,
    model: str = DEFAULT_COMPILER_MODEL,
    max_tokens: int = 16000,
    meter: Optional[UsageMeter] = None,
    purpose: str = "compile",
    **extra,
) -> T:
    """One Claude call whose answer is validated against ``output_model``."""
    client = _anthropic_client()
    start = time.perf_counter()
    response = client.messages.parse(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
        output_format=output_model,
        **extra,
    )
    elapsed = time.perf_counter() - start
    if meter is not None:
        u = response.usage
        meter.add(model, u.input_tokens or 0, u.output_tokens or 0, elapsed, purpose)
    parsed = response.parsed_output
    if parsed is None:  # refusal or truncated output
        text = "".join(getattr(b, "text", "") for b in response.content)
        raise RuntimeError(
            f"Structured output failed (stop_reason={response.stop_reason}): {text[:500]}"
        )
    return parsed


def dumps(obj, limit: int = 6000) -> str:
    """Compact JSON for prompts, truncated to ``limit`` characters."""
    s = json.dumps(obj, ensure_ascii=False, default=str)
    return s if len(s) <= limit else s[:limit] + " ...<truncated>"
