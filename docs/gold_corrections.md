# Corrections to the reference checker ("gold rules", RQ1)

The gold rules in `src/steadyagent/eval/gold.py` are a reference checker written separately from the
compiler, from the policy text (drafted with an AI coding assistant and reviewed by the team, see
`docs/ai_usage.md`), and used only for evaluation. When the compiled checks and the gold rules disagree, we read the policy
sentence and decide which side is correct. See also `dev_log.md`. Disagreements where the **compiled check** was wrong stay
as compiler errors in the results. Disagreements where the **gold rule** had left out a policy
sentence are fixed in the gold rule, and every such fix is listed here. This is a possible source of
bias, so the report gives the RQ1 numbers both before and after these fixes.

| Date | Domain / tool | Policy sentence the gold rules left out | Independent evidence | RQ1 before -> after |
|---|---|---|---|---|
| 2026-12-04 | airline / `update_reservation_baggages` | "Checked bag allowance: ... Each extra baggage is 50 dollars." Only bags above the free allowance are non-free. | All 2000 reservations in the airline DB satisfy `nonfree = max(0, total - allowance)`, and so does every tau2 ground-truth baggage action. | precision 0.960 -> 0.995 |
| 2026-12-04 | retail / `list_all_product_types`, `get_product_details`, `get_item_details` | "Once the user has been authenticated, you can provide the user with information about order, product, profile information." The gold rules had listed product lookups as not needing authentication. | Word for word in the retail policy (line 12). Found in the train-split false-block analysis, where the guard's block of a product lookup before authentication was counted as a false block. | no RQ1 change (product tools are not in RQ1) |
| 2026-12-04 | airline / `send_certificate` | "Do not proactively offer a compensation unless the user explicitly asks for one." | Word for word in the airline policy (Refunds and Compensation). The gold check is a keyword test over the user's messages. The RQ1 request for this tool now includes an explicit ask, so "allowed" cases still exist. | no change (other send_certificate disagreements remain, see below) |
| 2026-12-04 | retail / `modify_pending_order_items`, `exchange_delivered_order_items` | "If the user provides a gift card, it must have enough balance to cover the price difference." | The sentence appears word for word in both sections of the retail policy. | precision 0.998 -> 1.000 |

Compiler errors that are **not** corrected (they count against the compiler):

- airline / `update_reservation_flights`: the compiled check blocks every change to a basic-economy
  reservation. The policy allows a cabin change for basic economy when the flights stay the same.
  The result is 2 false blocks in RQ1.
- airline / `cancel_reservation`: the insurance alternative is an `llm` condition. Without the
  runtime judge, an ineligible reservation is allowed (2 missed violations in RQ1). With the judge,
  see `results/rq1/airline_judge.md`.

**`send_certificate` scenarios are under-specified.** The policy's certificate rules depend on which
reservation the user complains about, on whether its flights were cancelled ($100 x passengers) or
delayed ($50 x passengers, and only after the reservation was changed or cancelled), and on facts
the agent must confirm. Our RQ1 generator sends a fixed $100 without that context, and the gold rules
check only membership, insurance and cabin. The compiled checks that enforce the amount and the
"delayed, so change first" rules follow the policy, but RQ1 counts them as false blocks. We
therefore report RQ1 both with and without `send_certificate` and explain this. We decided this
before the final runs and did not change it after seeing the final numbers.
