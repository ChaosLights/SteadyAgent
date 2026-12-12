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
experiments/            config.yaml, run_experiments.py, analyze.py, eval_compiler.py (RQ1)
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

## Metrics

| Metric | Definition |
|---|---|
| Task success | tau2 reward = 1 (final database state + required information) |
| pass^k | per task C(c,k)/C(n,k) with c successes in n trials, averaged over tasks |
| Policy-violation rate | conversations with ≥1 executed call that breaks a gold rule (our reference checker). The trajectory is replayed on a fresh environment and each call is checked against the true state right before it ran. |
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
