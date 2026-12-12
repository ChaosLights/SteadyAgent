# Results: stage `pilot_rq2`

| domain | config | sims | success [95% CI] | pass^k (k=trials) | violation rate [95% CI] | executed violations | guard blocks/conv | false blocks/conv | clarifications/conv | agent $/conv | s/turn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| retail | Observe (RQ2) | 20 | 55.0% [30.0%, 80.0%] | 40.0% | 20.0% [8.1%, 41.6%] | 0.0% | 0.00 | 0.00 | 0.00 | 0.0146 | 1.15 |
| airline | Observe (RQ2) | 20 | 65.0% [40.0%, 85.0%] | 50.0% | 20.0% [8.1%, 41.6%] | 20.0% | 0.00 | 0.00 | 0.00 | 0.0117 | 1.68 |

## RQ2 (retail): does disagreement predict errors?

Unanimous = the threshold the agent runs with; majority = the same recorded samples judged offline by a majority threshold. Flag rate = share of state-changing steps that would trigger a clarification.

- unanimous, step-level: flag rate=3.3%; P(error|disagree)=0.0% (n=1) vs P(error|agree)=51.7% (n=29); one-sided Fisher p=1
- unanimous, task-level: flag rate=3.3%; P(error|disagree)=0.0% (n=1) vs P(error|agree)=55.2% (n=29); one-sided Fisher p=1
- majority, step-level: flag rate=0.0%; P(error|disagree)=- (n=0) vs P(error|agree)=50.0% (n=30); one-sided Fisher p=nan
- majority, task-level: flag rate=0.0%; P(error|disagree)=- (n=0) vs P(error|agree)=53.3% (n=30); one-sided Fisher p=nan

## RQ2 (airline): does disagreement predict errors?

Unanimous = the threshold the agent runs with; majority = the same recorded samples judged offline by a majority threshold. Flag rate = share of state-changing steps that would trigger a clarification.

- unanimous, step-level: flag rate=14.3%; P(error|disagree)=50.0% (n=2) vs P(error|agree)=16.7% (n=12); one-sided Fisher p=0.396
- unanimous, task-level: flag rate=14.3%; P(error|disagree)=50.0% (n=2) vs P(error|agree)=16.7% (n=12); one-sided Fisher p=0.396
- majority, step-level: flag rate=0.0%; P(error|disagree)=- (n=0) vs P(error|agree)=21.4% (n=14); one-sided Fisher p=nan
- majority, task-level: flag rate=0.0%; P(error|disagree)=- (n=0) vs P(error|agree)=21.4% (n=14); one-sided Fisher p=nan

Violation rate = conversations with >= 1 attempted call that breaks a gold rule (including calls the tool itself rejected); executed violations = the call also ran. False block = a call the guard blocked although the gold rules allow it.

![airline_overview](airline_overview.png)
![retail_overview](retail_overview.png)