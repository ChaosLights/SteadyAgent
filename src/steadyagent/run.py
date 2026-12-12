"""Run the tau2 CLI with the SteadyAgent variants registered.

    python -m steadyagent.run run --domain retail --agent steady_full \
        --agent-llm anthropic/claude-haiku-5-5 --agent-llm-args '{"thinking": {"type": "disabled"}}' ...

Every tau2 command and flag works unchanged; this wrapper only registers the
extra agents (steady_guard, steady_consensus, steady_full, steady_observe, ...)
before handing over to tau2.
"""

from __future__ import annotations

import sys

from steadyagent.utf8 import ensure_utf8_mode

import steadyagent.config  # noqa: E402,F401  (loads .env, sets TAU2_DATA_DIR, prices)


NL_JUDGE_LLM = "anthropic/claude-haiku-5-5"


def use_anthropic_nl_judge(model: str = NL_JUDGE_LLM) -> None:
    """tau2 grades retail natural-language assertions with an OpenAI model. We have
    no OpenAI key, so the same judge prompt runs on Haiku 5.5 for EVERY
    configuration (baseline included) - comparisons stay fair; absolute numbers
    may differ slightly from the official leaderboard judge (stated in the report)."""
    import re

    import tau2.evaluator.evaluator_nl_assertions as nl

    base_generate = nl.generate

    def generate(*args, **kwargs):
        msg = base_generate(*args, **kwargs)
        text = (msg.content or "").strip()
        m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)  # Haiku may wrap JSON in a fence
        if m:
            text = m.group(1).strip()
        elif not text.startswith("{") and "{" in text:
            text = text[text.index("{"): text.rindex("}") + 1]
        msg.content = text
        return msg

    nl.DEFAULT_LLM_NL_ASSERTIONS = model
    nl.DEFAULT_LLM_NL_ASSERTIONS_ARGS = {"max_tokens": 4096, "thinking": {"type": "disabled"}}
    nl.generate = generate


def main(argv: list[str] | None = None) -> None:
    ensure_utf8_mode()  # tau2 writes result files with the platform default encoding
    from steadyagent.agent import register_agents
    from steadyagent.config import register_litellm_prices
    from steadyagent.llm import track_cache_usage

    register_litellm_prices()
    track_cache_usage()
    register_agents()
    use_anthropic_nl_judge()
    from tau2.cli import main as tau2_main

    sys.argv = ["tau2"] + list(sys.argv[1:] if argv is None else argv)
    tau2_main()


if __name__ == "__main__":
    main()
