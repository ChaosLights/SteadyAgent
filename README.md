# SteadyAgent

**Reliable customer-service LLM agents via compiled policy checks and action consensus.**
COMS E6998-007 (Fall 2026) final project: Can Wu, Xinmian Sun, Kaizhuo Hu.

Tool-using LLM agents fail in two different ways:

1. **Policy violations.** The agent does something the business policy forbids, for example
   cancelling an airline reservation that is not eligible for cancellation.
2. **Decision uncertainty.** The action is allowed, but it may not be what the user meant, for example
   "cancel my pending order" when two orders are pending.

SteadyAgent wraps the official [tau2-bench](https://github.com/sierra-research/tau2-bench) LLM agent
with two safeguards. The LLM and the prompt stay the same.

| Component | Question it answers | How |
|---|---|---|
| **Policy Guard** | *Is this action allowed?* | An offline LLM compiler turns the natural-language policy into small, pure Python checks and validates them automatically. At runtime every tool call is checked before it runs, including read calls. A blocked call returns the failed condition to the agent, which can retry up to 3 times. |
| **Risk-based Consensus** | *Is this the right action?* | High-risk calls (state change, irreversible, or involving money; risk escalates within a session) are sampled N times. The call runs only if the samples agree. If they disagree, the agent asks the user a clarifying question. |

Research questions:
- **RQ1:** Can policies be compiled automatically into correct checks?
- **RQ2:** Is P(error | disagreement) > P(error | agreement)?
- **RQ3:** Does SteadyAgent improve success, pass^k and compliance at acceptable cost, and does it transfer from retail to airline?

```
                 offline (once per domain)                                runtime (every turn)
 policy.md ─┐                                              user ──► LLM proposes next step
 tools     ─┼─► LLM compiler ─► rules = tool + AND/OR          │          │ tool call?
 records   ─┘   (split, classify,  conditions                  │          ▼
                 ground, codegen)   ├ data checks  ──────────► Policy Guard (fetch records, run checks)
                       │            ├ conversation checks       │   blocked ─► feedback, retry ≤ 3, else explain
                       ▼            └ llm (Haiku judge, when   │   allowed ─► risk tier (+ session escalation)
          auto-validation: static safety,     decisive)         │                 high ─► sample N proposals
          field existence, should-pass /                        │                    agree ─► execute
          should-block tests, 1 repair round                    │                    disagree ─► ask the user
                                                                ▼
                                                    tau2 environment executes the call
```

## Results

Full write-up: `report/` (ACM format). Test splits, Claude Haiku 5.5 for everything, 2 trials per task.

| Domain | Configuration | Success | pass^2 | Violation rate | False blocks/conv | Agent $/conv |
|---|---|---|---|---|---|---|
| retail (80 conv.) | Baseline | 70.0% | 60.0% | 3.8% | 0.00 | 0.0025 |
| | Guard only | 67.5% | 57.5% | **0.0%** | 0.14 | 0.0025 |
| | Consensus only | 71.2% | 55.0% | 7.5% | 0.00 | 0.0031 |
| | Full | 68.8% | 57.5% | **0.0%** | 0.20 | 0.0032 |
| airline (40 conv.) | Baseline | 60.0% | 50.0% | 25.0% | 0.00 | 0.0025 |
| | Guard only | 55.0% | 50.0% | **0.0%** | 0.15 | 0.0026 |
| | Consensus only | 55.0% | 50.0% | 20.0% | 0.00 | 0.0030 |
| | Full | 52.5% | 45.0% | **0.0%** | 0.17 | 0.0032 |

- **RQ1:** the 3-run compile ensemble reaches precision / recall 1.000 / 1.000 on retail (560 labeled
  scenarios) and 0.954 / 1.000 on airline (508), with no human edits to the rules
  (`results/rq1/*_runs.md`).
- **RQ2:** on retail, steps where the samples disagree are wrong 62.5% of the time vs 19.5% when
  they agree (one-sided Fisher p = 0.012), but only 8 of 203 steps disagree (`results/rq2/summary.md`).
- **RQ3:** the guard removes every measured violation in both domains, including airline, whose
  rules we never edited. Success differences are within the 95% intervals (about ±12 points on
  retail, ±20 on airline); the full system costs 28% more. Intervals and all columns:
  `results/full/summary.md`.

![RQ3 retail](results/full/retail_overview.png)
![RQ3 airline](results/full/airline_overview.png)

## Repository layout

```
src/steadyagent/
  agent.py              SteadyAgent (tau2 HalfDuplexAgent): guard + consensus loop, tau2 registration
  run.py                `python -m steadyagent.run ...` = tau2 CLI with the SteadyAgent variants registered
  compiler/             offline policy compiler (prompts, pipeline, schema, CLI)
  runtime/              guard.py, consensus.py, risk.py, context.py (conversation tracker)
  sandbox.py            AST whitelist + restricted execution of compiled checks
  eval/gold.py          reference checker / gold rules (evaluation only, never used by the agent)
  eval/metrics.py       success, pass^k, violations (trajectory replay), cost, RQ2 rows
compiled/               compiler outputs: <domain>.policy.json (loaded at runtime), <domain>_checks.py, tests, report
experiments/            config.yaml, run_experiments.py, analyze.py, eval_compiler.py (RQ1), demo_check.py
tools/                  make_report_figures.py (report figures from results/, no LLM calls)
report/                 final report (LaTeX source + figures)
demo/                   Streamlit live demo (baseline vs SteadyAgent side by side) + scenarios
tests/                  offline unit tests (stub LLM, real tau2 databases, no API calls)
docs/                   architecture, presentation notes, TA feedback, AI-usage acknowledgment
results/                summaries and figures of our runs
third_party/tau2-bench  tau2-bench as a git submodule, pinned to commit eb922f2 (unmodified)
```

## Setup (Windows, macOS, Linux)

Requires Python 3.12 and [uv](https://docs.astral.sh/uv/).

```powershell
git clone --recurse-submodules https://github.com/ChaosLights/SteadyAgent; cd SteadyAgent
# already cloned without submodules? run: git submodule update --init
uv sync --group dev
copy .env.example .env      # then paste your key: ANTHROPIC_API_KEY=...
```

If you don't use uv: `python -m venv .venv`, activate it, then `pip install -e third_party/tau2-bench -r requirements.txt -e .`.

## Usage

**1. Compile the policies** (once per domain, a few minutes each, well under $1 with Claude Haiku 5.5):

```powershell
uv run python -m steadyagent.compiler --domain retail
uv run python -m steadyagent.compiler --domain airline
uv run python experiments/eval_compiler.py --domain retail     # RQ1 precision / recall (no LLM calls)
```

**2. Live demo**

```powershell
uv run streamlit run demo/app.py
```

Pick a domain and play the customer. The scenario lines in the sidebar come from real database records.
The two scenarios we presented (`demo/recordings/_demo/1_privacy.json`, `2_flown_cancel.json`) are pinned:
when the first customer line matches exactly, both sides play back a run recorded with this app by
`experiments/demo_check.py` (the baseline makes the mistake in only some live runs), and the
recorded tool calls are applied to each side's database. Any other input runs live.
The left side is the official baseline agent. The right side is SteadyAgent and shows fired checks,
blocks and votes. Each side has its own database copy; the "Compare the two databases" box shows
whether, for example, the baseline cancelled a reservation that SteadyAgent refused to cancel.

**3. Experiments**

```powershell
uv run python experiments/run_experiments.py --stage smoke --yes   # 1 task, checks the pipeline
uv run python experiments/run_experiments.py --stage pilot         # prints the plan and cost estimate
uv run python experiments/run_experiments.py --stage pilot --yes
uv run python experiments/analyze.py --stage pilot                 # results/pilot/summary.md + figures
```

The stages (`smoke`, `pilot`, `full`, `rq2`) are defined in `experiments/config.yaml`. Every
configuration uses the same LLM (Claude Haiku 5.5) for the agent and the user simulator. Raw tau2
results are written to `third_party/tau2-bench/data/simulations/steady_<stage>_<domain>_<agent>/`
and can be browsed with `uv run tau2 view`.

Any tau2 command also works with the SteadyAgent variants:

```powershell
uv run python -m steadyagent.run run --domain airline --agent steady_full --agent-llm anthropic/claude-haiku-5-5 --agent-llm-args '{\"thinking\": {\"type\": \"disabled\"}}' --user-llm anthropic/claude-haiku-5-5 --user-llm-args '{\"thinking\": {\"type\": \"disabled\"}}' --num-tasks 5 --num-trials 1
```

Agents: `steady_guard`, `steady_consensus`, `steady_full`, `steady_full_majority`,
`steady_consensus_majority`, `steady_observe` (RQ2 observation mode), and `steady_baseline`.

**4. Tests** (offline, no API key needed)

```powershell
uv run pytest -q
```

47 tests. Unit tests cover the sandbox, the conversation tracker, normalization and voting, risk
escalation, metrics and the compiler schema. Integration tests run the full SteadyAgent turn loop
(guard, retries, forced reply, consensus, observation mode, compile-ensemble vote) with a stubbed
LLM on the real tau2 databases. The `smoke` stage below is the end-to-end check with real API calls
(one task, a few cents).

## Reproducing the report

All result files are in the repo, so the tables and figures can be rebuilt without any API calls.
Re-running the experiments needs an API key; every runner prints its plan and cost estimate first
and waits for `--yes`.

| Result | Command | Output | API cost |
|---|---|---|---|
| Compile ensemble (3 runs per domain) | `uv run python -m steadyagent.compiler --domain airline --out-dir compiled/runs/airline/run1` (run1..run3, both domains) | `compiled/runs/<domain>/runK/` | ~$0.15 per run |
| RQ1 precision / recall | `uv run python experiments/eval_compiler.py --domain airline --runs` | `results/rq1/<domain>_runs.md` | none |
| RQ3 table | `uv run python experiments/run_experiments.py --stage full --yes` then `uv run python experiments/analyze.py --stage full` | `results/full/summary.md` | a few dollars incl. user simulator |
| RQ2 table | `... --stage rq2 --yes` then `analyze.py --stage rq2` | `results/rq2/summary.md` | ~$1 |
| Report figures | `uv run python tools/make_report_figures.py` | `report/figures/*.pdf` | none |

LLM outputs vary between runs even with the same model (Claude Haiku 5.5 only accepts default
sampling), so re-runs give numbers close to, not identical with, ours. Development history and
every fix to the reference checker: `docs/dev_log.md`, `docs/gold_corrections.md`.

**Performance.** Compiled checks are plain Python, so the guard adds no LLM call in the common case.
Consensus samples run in parallel and only on high-risk steps. Prompt caching is on for every
configuration (about 95% of agent input tokens are cache reads). Conversations run concurrently
(`max_concurrency` in `experiments/config.yaml`).

## Metrics

| Metric | Definition |
|---|---|
| Task success | tau2 reward = 1 (final database state + required information) |
| pass^k | per task C(c,k)/C(n,k) with c successes in n trials, averaged over tasks |
| Policy-violation rate | conversations with ≥1 attempted call that breaks a gold rule (our reference checker), including calls the tool itself rejected; "executed violations" counts only calls that ran. The trajectory is replayed on a fresh environment and each call is checked against the true state right before it ran. |
| Compiled-rule precision / recall | guard decisions vs gold labels on scenarios built from real records (`experiments/eval_compiler.py`) |
| Extra clarification rate | consensus-triggered clarification questions per conversation (policy-required confirmations excluded) |
| Cost / latency | agent tokens × price (all internal calls included: blocked attempts, votes), seconds per agent turn |
| RQ2 | in observation mode, P(error \| disagreement) vs P(error \| agreement); an error is an executed write that matches no ground-truth action (step level) or a failed task (task level). One-sided Fisher test. |

Ground-truth task annotations are used **only** in offline analysis, never at runtime.

## Cost

Claude Haiku 5.5 costs $0.10 / $0.50 per million input / output tokens. One retail conversation
(agent + user simulator) costs a few cents. `run_experiments.py` prints an estimate before
anything runs. We use the cheapest model, Claude Haiku 5.5, for everything: agent, user simulator
and the one-off policy compiler. Pass `--model claude-sonnet-5-5` to the compiler to compare a
stronger compiler model.

## Troubleshooting

- **`400 ... temperature`**: Claude Haiku 5.5 rejects non-default sampling parameters. Always pass
  `--agent-llm-args` / `--user-llm-args` (tau2's default is `{"temperature": 0.0}`). The experiment
  runner does this for you.
- **`No compiled policy found`**: run the compiler for that domain first.
- **`AuthenticationError`**: check `ANTHROPIC_API_KEY` in `.env` (never commit this file).
- **LiteLLM cost warnings**: the pinned LiteLLM may not know the newest models. SteadyAgent registers their prices at startup, and the analysis computes cost from token usage.
- **Rate limits**: lower `max_concurrency` in `experiments/config.yaml`.
- **`third_party/tau2-bench` is empty / `No module named tau2`**: the submodule was not cloned. Run
  `git submodule update --init`, then `uv sync --group dev` again.
- **`uv` not found**: install it from https://docs.astral.sh/uv/, or use the pip route under Setup.
- **Demo port already in use**: `uv run streamlit run demo/app.py --server.port 8502`.
- **Demo shows no difference between the two sides**: live runs vary; the two pinned scenarios
  replay recorded runs only when the first line matches the sidebar text exactly.

## Scope and limitations

Out of scope: field-level read permissions and long-horizon cumulative risk. Conditions the compiler
marks "llm" (not code-checkable) are advisory, except when one is decisive in an `any` rule; then a
small Haiku judge decides it. Checks that fail automatic validation are
kept as "unverified" and are **not** enforced. The confirmation detector is a keyword heuristic.
See `docs/architecture.md` for design details.

## Acknowledgments

Built on tau2-bench (Sierra Research). The guard design follows the idea of deterministic data-flow
control from Summers et al. (2026), *Deterministic Data Flow Control Improves Agent Utility and
Reduces Safety Violations*, VLDB 2026 Workshop NOVAS. Unlike that work, our checks are compiled
without manual curation. AI-assistance disclosure: `docs/ai_usage.md`.
