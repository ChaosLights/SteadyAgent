from steadyagent.config import cost_from_usage


def test_uncached_cost_unchanged():
    # 10k input + 1k output on Haiku 5.5: 10k * 0.10 + 1k * 0.50 per 1M
    assert abs(cost_from_usage("anthropic/claude-haiku-5-5", 10_000, 1_000) - 0.0015) < 1e-12


def test_cache_reads_and_writes_repriced():
    # prompt_tokens is the TOTAL input (LiteLLM): 100 uncached + 9000 read + 900 written
    c = cost_from_usage("anthropic/claude-haiku-5-5", 10_000, 0,
                        cache_read_tokens=9_000, cache_write_tokens=900)
    expected = (100 + 9_000 * 0.10 + 900 * 1.25) * 0.10 / 1e6
    assert abs(c - expected) < 1e-12
