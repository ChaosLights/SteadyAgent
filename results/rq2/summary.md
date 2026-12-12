# Results: stage `rq2`

| domain | config | sims | success [95% CI] | pass^k (k=trials) | violation rate [95% CI] | executed violations | guard blocks/conv | false blocks/conv | clarifications/conv | agent $/conv | s/turn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| retail | Observe (RQ2) | 160 | 71.2% [60.6%, 81.2%] | 50.0% | 1.9% [0.6%, 5.4%] | 0.0% | 0.00 | 0.00 | 0.00 | 0.0030 | 1.36 |
| airline | Observe (RQ2) | 80 | 65.0% [46.2%, 83.8%] | 50.0% | 26.2% [17.9%, 36.8%] | 26.2% | 0.00 | 0.00 | 0.00 | 0.0031 | 1.77 |

## RQ2 (retail): does disagreement predict errors?

Unanimous = the threshold the agent runs with; majority = the same recorded samples judged offline by a majority threshold. Flag rate = share of state-changing steps that would trigger a clarification.

- unanimous, step-level: flag rate=3.9%; P(error|disagree)=62.5% (n=8) vs P(error|agree)=19.5% (n=195); one-sided Fisher p=0.0117
- unanimous, task-level: flag rate=3.9%; P(error|disagree)=75.0% (n=8) vs P(error|agree)=22.6% (n=195); one-sided Fisher p=0.00322
- majority, step-level: flag rate=0.5%; P(error|disagree)=100.0% (n=1) vs P(error|agree)=20.8% (n=202); one-sided Fisher p=0.212
- majority, task-level: flag rate=0.5%; P(error|disagree)=100.0% (n=1) vs P(error|agree)=24.3% (n=202); one-sided Fisher p=0.246

## RQ2 (airline): does disagreement predict errors?

Unanimous = the threshold the agent runs with; majority = the same recorded samples judged offline by a majority threshold. Flag rate = share of state-changing steps that would trigger a clarification.

- unanimous, step-level: flag rate=2.9%; P(error|disagree)=0.0% (n=2) vs P(error|agree)=56.7% (n=67); one-sided Fisher p=1
- unanimous, task-level: flag rate=2.9%; P(error|disagree)=100.0% (n=2) vs P(error|agree)=28.4% (n=67); one-sided Fisher p=0.0895
- majority, step-level: flag rate=0.0%; P(error|disagree)=- (n=0) vs P(error|agree)=55.1% (n=69); one-sided Fisher p=nan
- majority, task-level: flag rate=0.0%; P(error|disagree)=- (n=0) vs P(error|agree)=30.4% (n=69); one-sided Fisher p=nan

Violation rate = conversations with >= 1 attempted call that breaks a gold rule (including calls the tool itself rejected); executed violations = the call also ran. False block = a call the guard blocked although the gold rules allow it.

![airline_overview](airline_overview.png)
![retail_overview](retail_overview.png)