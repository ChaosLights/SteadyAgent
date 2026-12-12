# Development log: domain-agnostic fixes and where we found them

Retail is the development domain and airline is the transfer domain. We never hand-edit compiled
rules in either domain. We did make domain-agnostic changes to the compiler and the runtime. Some of
them were triggered by problems we saw on airline, so the transfer result is not fully "blind". Every
such change is listed here and disclosed in the report. After each compiler change, both domains are
recompiled with the same final pipeline.

| Date | Found on | Problem | Fix (applies to every domain) |
|---|---|---|---|
| 12/03 | retail (RQ1) | Mention checks compared exact ids, so a user saying "my PayPal" did not count as mentioning `paypal_7644869`. | `context.py` builds aliases from tool outputs (names, payment sources, brand + last four). |
| 12/04 | airline (demo, RQ1) | An `any` rule (cancellation eligibility) with an untested alternative failed open. | Compiler step: generate extra tests for conditions that have no valid test yet. |
| 12/04 | airline (RQ1) | `llm` alternatives in `any` rules were never evaluated, so the rule could never block. | Runtime Haiku judge, used only when such a condition is decisive (`runtime/llm_judge.py`). Only "violated" blocks. |
| 12/04 | airline (live demo) | **Deadlock.** The identity tool (`get_user_details`) was itself guarded by "the user must be verified", so the agent could never verify the user. The RQ1 scenarios did not include identity tools, so RQ1 missed it. | The guard checks a call to an `arg:<param>` identity tool as if `<param>` were the verified user, but only while nobody is verified yet. Blocked calls now say which tool verifies identity. RQ1 now includes identity-tool scenarios. |
| 12/04 | airline (live demo) | For `any` rules, the feedback listed the failed alternatives as if all of them were required. | The feedback now says "at least ONE of the following must hold". |
| 12/04 | pilot (test split, both domains) | **Over-blocking by mention checks.** 85–90% of the guard's blocks were calls the gold rules allow (airline: about 2 false blocks per conversation). The cause was `user_mentioned` needing the literal value: "San Francisco" did not count for `SFO`, and values taken from the user's own records ("same as my current reservation", "his birthday is in my profile") did not count either. | `user_mentioned` also counts (a) values listed in an agent message that the user explicitly said yes to, and (b) descriptive values (not numbers, not ids) from records retrieved in the conversation. Ids and amounts still have to come from the user. The prompt text describing the API changed, so both domains were recompiled. Validated on the **train** splits (stage `dev_fix`), not on test. New metric: false blocks per conversation (`eval/metrics.py`). |
| 12/04 | both (RQ1 after recompiling) | **Compile variance.** The recompiled policies (same pipeline) made new, run-specific mistakes. Retail `modify_user_address` got an extra condition. Airline `send_certificate` now required "after a change or cancellation". Airline `cancel_reservation` lost its flown-segment check (unverified). RQ1 precision dropped to 0.965 (retail) and 0.953 (airline). | Compile ensemble: 3 independent runs, majority vote at runtime (`EnsembleGuard`). RQ1 reports every single run and the ensemble (`results/rq1/<domain>_runs.md`). |
| 12/04 | train splits (stage `dev_fix`) | After the grounding fix, airline false blocks fell from about 2.0 to 0.6 per conversation. Retail got worse (1.0 per conversation, success 60% vs 100%). The new compile runs had added "the product id must come from the conversation" to product lookups, and the id came from a `{"T-Shirt": "9523456873"}` map that the alias builder did not understand. | (a) Aliases also come from `{display name: id}` maps. (b) **Read-only tools enforce only identity/ownership and data checks.** Process checks (mentions, confirmations) apply only to state-changing tools. A read cannot change the database, and privacy is still covered by the ownership checks (`ctx.verified_user_id`). Re-validated on the train splits. |
| 12/04 | both | tau2's natural-language-assertion grader needs an OpenAI key. | The same grader prompt runs on Haiku 5.5 for every configuration (`run.py`). |

Known compiler errors that we leave in place (they count against the compiler):

- airline `update_reservation_flights`: blocks cabin changes on basic economy, which the policy
  allows (2 false blocks in RQ1).
- retail `find_user_id_by_name_zip`: follows the tool description ("by default, find user id by
  email") with process checks. Since the read-only rule, these checks are not enforced, because the
  tool does not change state.
- `transfer_to_human_agents` (both domains): "the user asked for a human" is compiled as a keyword
  check ("human", "agent", ...), so "get me someone who can" is missed and the transfer is blocked.
  This is a limitation of code checks for intent. A future fix is to compile such conditions as
  `llm` conditions for the runtime judge.

## Experiment setup changes (12/05)

| Change | Why | Effect on results |
|---|---|---|
| Prompt caching for every LLM call of the agents and the user simulator (`cache_control_injection_points` in `experiments/config.yaml`). Cost is computed with cache prices (reads 0.1x, writes 1.25x of the input price; `config.cost_from_usage`, `llm.track_cache_usage`). | In the pilot, 89-93% of the agent cost was input tokens: every turn re-sends the policy and the conversation so far. | None on model outputs; same for every configuration. On one train conversation (stage `cache_check`), 84% (baseline) and 97% (full system) of the input came from the cache, and agent cost fell by 66% and 78%. Stages before `full` ran without caching, so their costs are not comparable to the final ones. |
| Stage `full` (team decision, plan B): 4 configurations x all test tasks x 2 trials. `steady_full_majority` is not run. | Budget. | pass^k is reported up to k=2. Majority vs unanimous is compared offline: the observation-mode votes are re-judged with a majority threshold (`analyze.py`, RQ2 section). |
| Stage `rq2`: observation mode x all test tasks x 4 trials. | Disagreements are rare (3 of 44 steps in the pilot), so RQ2 needs more steps. | - |
