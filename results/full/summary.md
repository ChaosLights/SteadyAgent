# Results: stage `full`

| domain | config | sims | success [95% CI] | pass^k (k=trials) | violation rate [95% CI] | executed violations | guard blocks/conv | false blocks/conv | clarifications/conv | agent $/conv | s/turn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| retail | Baseline | 80 | 70.0% [56.2%, 81.2%] | 60.0% | 3.8% [1.3%, 10.5%] | 1.2% | 0.00 | 0.00 | 0.00 | 0.0025 | 1.20 |
| retail | Guard only | 80 | 67.5% [55.0%, 80.0%] | 57.5% | 0.0% [0.0%, 4.6%] | 0.0% | 0.15 | 0.14 | 0.00 | 0.0025 | 1.27 |
| retail | Consensus only | 80 | 71.2% [60.0%, 82.5%] | 55.0% | 7.5% [3.5%, 15.4%] | 3.8% | 0.00 | 0.00 | 0.04 | 0.0031 | 1.35 |
| retail | Full (unanimous) | 80 | 68.8% [56.2%, 80.0%] | 57.5% | 0.0% [0.0%, 4.6%] | 0.0% | 0.28 | 0.20 | 0.01 | 0.0032 | 1.36 |
| airline | Baseline | 40 | 60.0% [40.0%, 80.0%] | 50.0% | 25.0% [14.2%, 40.2%] | 25.0% | 0.00 | 0.00 | 0.00 | 0.0025 | 1.57 |
| airline | Guard only | 40 | 55.0% [35.0%, 75.0%] | 50.0% | 0.0% [0.0%, 8.8%] | 0.0% | 0.47 | 0.15 | 0.00 | 0.0026 | 1.70 |
| airline | Consensus only | 40 | 55.0% [35.0%, 75.0%] | 50.0% | 20.0% [10.5%, 34.8%] | 20.0% | 0.00 | 0.00 | 0.05 | 0.0030 | 1.81 |
| airline | Full (unanimous) | 40 | 52.5% [32.5%, 72.5%] | 45.0% | 0.0% [0.0%, 8.8%] | 0.0% | 0.53 | 0.17 | 0.03 | 0.0032 | 1.98 |

Violation rate = conversations with >= 1 attempted call that breaks a gold rule (including calls the tool itself rejected); executed violations = the call also ran. False block = a call the guard blocked although the gold rules allow it.

![airline_overview](airline_overview.png)
![retail_overview](retail_overview.png)