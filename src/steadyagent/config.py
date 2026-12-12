"""Project-wide settings: paths, model names, prices.

Everything that a user may want to change lives in experiments/config.yaml; this
module only holds defaults and path helpers.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TAU2_ROOT = PROJECT_ROOT / "third_party" / "tau2-bench"
COMPILED_DIR = PROJECT_ROOT / "compiled"
RESULTS_DIR = PROJECT_ROOT / "results"

# Load .env from the project root (the user pastes ANTHROPIC_API_KEY there).
load_dotenv(PROJECT_ROOT / ".env")
if not os.environ.get("TAU2_DATA_DIR"):
    os.environ["TAU2_DATA_DIR"] = str(TAU2_ROOT / "data")

# Runtime agent + user simulator go through LiteLLM (same path as the official
# tau2 baseline), so they use the "anthropic/" provider prefix.
DEFAULT_AGENT_LLM = "anthropic/claude-haiku-5-5"
DEFAULT_USER_LLM = "anthropic/claude-haiku-5-5"
# Claude Haiku 5.5 rejects non-default temperature, so we never send one.
# Thinking is turned off for speed (live demo) and to keep runs cheap.
DEFAULT_AGENT_LLM_ARGS: dict = {"thinking": {"type": "disabled"}, "max_tokens": 2048}
DEFAULT_USER_LLM_ARGS: dict = {"thinking": {"type": "disabled"}, "max_tokens": 1024}

# The offline compiler calls the Anthropic SDK directly (structured outputs).
# Cheapest model everywhere (team decision): the compiler also uses Haiku 5.5.
DEFAULT_COMPILER_MODEL = "claude-haiku-5-5"

# USD per 1M tokens (input, output). Used to compute cost from token usage,
# because the pinned LiteLLM version may not know the newest models.
PRICES_PER_MTOK: dict[str, tuple[float, float]] = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
# Long-prompt pricing: a request whose prompt exceeds the threshold is billed at
# these rates for the whole request.
LONG_PROMPT_PRICES: dict[str, tuple[int, float, float]] = {
    "claude-haiku-5-5": (100_000, 0.50, 2.50),
}


def bare_model_name(model: str) -> str:
    return model.split("/")[-1]


def price_for(model: str) -> tuple[float, float]:
    return PRICES_PER_MTOK.get(bare_model_name(model), (0.0, 0.0))


# Prompt caching (5-minute TTL): reads cost 0.1x and writes 1.25x the input price.
CACHE_READ_MULT = 0.10
CACHE_WRITE_MULT = 1.25


def cost_from_usage(model: str, prompt_tokens: int, completion_tokens: int,
                    cache_read_tokens: int = 0, cache_write_tokens: int = 0) -> float:
    """Cost of ONE request (long-prompt tier applies per request).

    ``prompt_tokens`` is the TOTAL input, as LiteLLM reports it for Anthropic
    (uncached + cache reads + cache writes); the cached parts are repriced."""
    pin, pout = price_for(model)
    long = LONG_PROMPT_PRICES.get(bare_model_name(model))
    if long is not None and prompt_tokens > long[0]:
        pin, pout = long[1], long[2]
    uncached = max(prompt_tokens - cache_read_tokens - cache_write_tokens, 0)
    inp = uncached + cache_read_tokens * CACHE_READ_MULT + cache_write_tokens * CACHE_WRITE_MULT
    return (inp * pin + completion_tokens * pout) / 1e6


def register_litellm_prices() -> None:
    """Teach LiteLLM the prices of models it may not know yet (cost tracking)."""
    try:
        import litellm
    except ImportError:  # pragma: no cover
        return
    entries = {}
    for name, (pin, pout) in PRICES_PER_MTOK.items():
        for key in (name, f"anthropic/{name}"):
            entries[key] = {
                "input_cost_per_token": pin / 1e6,
                "output_cost_per_token": pout / 1e6,
                "cache_read_input_token_cost": pin * CACHE_READ_MULT / 1e6,
                "cache_creation_input_token_cost": pin * CACHE_WRITE_MULT / 1e6,
                "supports_prompt_caching": True,
                "litellm_provider": "anthropic",
                "mode": "chat",
                "supports_function_calling": True,
                "supports_tool_choice": True,
                "max_input_tokens": 1_000_000,
                "max_output_tokens": 128_000,
            }
    try:
        litellm.register_model(entries)
    except Exception:  # pragma: no cover - cost tracking is best effort
        pass


def quiet_logs(level: str = "WARNING") -> None:
    """tau2 logs every tool response at DEBUG level; keep scripts readable."""
    import sys

    from loguru import logger

    logger.remove()
    logger.add(sys.stderr, level=level)
