# Results: stage `pilot`

| domain | config | sims | success [95% CI] | pass^k (k=trials) | violation rate [95% CI] | executed violations | guard blocks/conv | false blocks/conv | clarifications/conv | agent $/conv | s/turn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| retail | Baseline | 20 | 65.0% [40.0%, 90.0%] | 50.0% | 15.0% [5.2%, 36.0%] | 0.0% | 0.00 | 0.00 | 0.00 | 0.0114 | 1.02 |
| retail | Guard only | 20 | 70.0% [45.0%, 95.0%] | 60.0% | 0.0% [0.0%, 16.1%] | 0.0% | 0.40 | 0.30 | 0.00 | 0.0119 | 1.04 |
| retail | Consensus only | 20 | 80.0% [60.0%, 100.0%] | 70.0% | 10.0% [2.8%, 30.1%] | 0.0% | 0.00 | 0.00 | 0.15 | 0.0161 | 1.21 |
| retail | Full (unanimous) | 20 | 70.0% [50.0%, 90.0%] | 50.0% | 0.0% [0.0%, 16.1%] | 0.0% | 0.40 | 0.35 | 0.05 | 0.0154 | 1.10 |
| airline | Baseline | 20 | 60.0% [35.0%, 85.0%] | 50.0% | 20.0% [8.1%, 41.6%] | 20.0% | 0.00 | 0.00 | 0.00 | 0.0082 | 1.60 |
| airline | Guard only | 20 | 45.0% [20.0%, 75.0%] | 40.0% | 0.0% [0.0%, 16.1%] | 0.0% | 2.25 | 1.95 | 0.00 | 0.0109 | 1.89 |
| airline | Consensus only | 20 | 55.0% [30.0%, 80.0%] | 40.0% | 20.0% [8.1%, 41.6%] | 20.0% | 0.00 | 0.00 | 0.05 | 0.0111 | 1.66 |
| airline | Full (unanimous) | 20 | 60.0% [30.0%, 85.0%] | 50.0% | 0.0% [0.0%, 16.1%] | 0.0% | 2.30 | 2.10 | 0.00 | 0.0162 | 1.79 |

Violation rate = conversations with >= 1 attempted call that breaks a gold rule (including calls the tool itself rejected); executed violations = the call also ran. False block = a call the guard blocked although the gold rules allow it.

![airline_overview](airline_overview.png)
![retail_overview](retail_overview.png)