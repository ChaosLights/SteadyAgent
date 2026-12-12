# Data

We use no private data. All data comes from **tau2-bench** (`third_party/tau2-bench/data/tau2/domains/`):

| domain | policy | database | tasks (test / train) |
|---|---|---|---|
| retail | `retail/policy.md` | `retail/db.json` (users, orders, products) | 40 / 74 |
| airline | `airline/policy.md` | `airline/db.json` (users, reservations, flights) | 20 / 30 |

- Development uses the retail **train** split. Results are reported on the **test** splits of retail
  and airline. Airline is the transfer domain: compiled with the same domain-agnostic compiler and no
  hand-written rules.
- Task ground truth (`evaluation_criteria`) is used only by the tau2 evaluator and our offline
  analysis, never by the agent.
- Raw simulation outputs: `third_party/tau2-bench/data/simulations/` (git-ignored). Summaries are copied to `results/`.
