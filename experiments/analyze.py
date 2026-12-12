"""Analyse a finished stage: success, pass^k, violations, clarifications, cost,
plus RQ2 (disagreement vs error) when observation runs exist.

    python experiments/analyze.py --stage pilot
Outputs results/<stage>/summary.json, summary.md and figures.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments"))

from run_experiments import plan  # noqa: E402

from steadyagent.eval.metrics import (  # noqa: E402
    load_results,
    rq2_observations,
    simulations_dir,
    summarize_run,
)

LABELS = {"llm_agent": "Baseline", "steady_guard": "Guard only", "steady_consensus": "Consensus only",
          "steady_full": "Full (unanimous)", "steady_full_majority": "Full (majority)",
          "steady_consensus_majority": "Consensus (majority)", "steady_observe": "Observe (RQ2)"}


def fisher_exact_greater(a: int, b: int, c: int, d: int) -> float:
    """One-sided Fisher test that row 1 (a errors of a+b) has a higher error rate than row 2."""
    n1, n2, k = a + b, c + d, a + c
    n = n1 + n2

    def p(x):
        return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(n, k)

    return sum(p(x) for x in range(a, min(n1, k) + 1))


def rq2(rows: list[dict], agree_key: str = "agree") -> dict:
    """``agree_key``: "agree" = unanimous threshold (as run), "majority_agree" = the same
    recorded samples judged by a majority threshold (offline comparison of thresholds)."""
    out = {}
    for level, key in (("step", "step_error"), ("task", "task_failure")):
        rs = rows if level == "step" else [dict(r, task_failure=not r["task_success"]) for r in rows]
        dis = [r for r in rs if not r[agree_key]]
        agr = [r for r in rs if r[agree_key]]
        a = sum(r[key] for r in dis)
        c = sum(r[key] for r in agr)
        out[level] = {
            "n_disagree": len(dis), "n_agree": len(agr),
            "flag_rate": len(dis) / len(rs) if rs else float("nan"),
            "p_error_given_disagree": a / len(dis) if dis else float("nan"),
            "p_error_given_agree": c / len(agr) if agr else float("nan"),
            "fisher_p_one_sided": fisher_exact_greater(a, len(dis) - a, c, len(agr) - c) if dis and agr else float("nan"),
        }
    return out


def fmt(x, pct=True):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    return f"{100 * x:.1f}%" if pct else f"{x:.4f}"


def figures(summaries: list[dict], out_dir: Path) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    paths = []
    for domain in sorted({s["domain"] for s in summaries}):
        ss = [s for s in summaries if s["domain"] == domain and s["pass_k"]]
        if not ss:
            continue
        fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
        for s in ss:
            ks = sorted(int(k) for k in s["pass_k"])
            ax[0].plot(ks, [s["pass_k"][k] if k in s["pass_k"] else s["pass_k"][str(k)] for k in ks],
                       marker="o", label=s["label"])
        ax[0].set_title(f"{domain}: pass^k"); ax[0].set_xlabel("k"); ax[0].set_ylim(0, 1); ax[0].legend(fontsize=8)
        names = [s["label"] for s in ss]
        ax[1].bar(names, [s["violation_rate"] for s in ss], color="#c0504d")
        ax[1].set_title("conversations with >=1 policy violation"); ax[1].tick_params(axis="x", rotation=30)
        ax[2].bar(names, [s["agent_cost_per_sim"] for s in ss], color="#4f81bd")
        ax[2].set_title("agent cost per conversation (USD)"); ax[2].tick_params(axis="x", rotation=30)
        fig.tight_layout()
        p = out_dir / f"{domain}_overview.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        paths.append(p)
    return paths


def main() -> int:
    from steadyagent.utf8 import ensure_utf8_mode

    ensure_utf8_mode()
    from steadyagent.config import quiet_logs

    quiet_logs()
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(ROOT / "experiments" / "config.yaml"))
    ap.add_argument("--stage", required=True)
    ap.add_argument("--no-violations", action="store_true", help="skip gold replay (faster)")
    args = ap.parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    out_dir = ROOT / "results" / args.stage
    out_dir.mkdir(parents=True, exist_ok=True)
    summaries, rq2_rows = [], {}
    for job in plan(cfg, args.stage, None):
        path = simulations_dir() / job["name"]
        if not path.exists():
            print(f"missing run: {job['name']}")
            continue
        res = load_results(path)
        if job["agent"] == "steady_observe":
            rq2_rows[job["domain"]] = rq2_observations(res, job["domain"])
        s = summarize_run(res, job["domain"], LABELS.get(job["agent"], job["agent"]), model=cfg["agent_llm"],
                          with_violations=not args.no_violations)
        s["agent"] = job["agent"]
        summaries.append(s)
        print(f"{job['domain']:<8} {s['label']:<18} success={fmt(s['success'])} "
              f"pass^{s['num_trials']}={fmt(s['pass_k'].get(s['num_trials']))} "
              f"violations={fmt(s['violation_rate'])} cost/sim=${s['agent_cost_per_sim']:.4f}")
    report = {"stage": args.stage, "summaries": summaries,
              "rq2": {d: {"unanimous": rq2(rows, "agree"), "majority": rq2(rows, "majority_agree")}
                      for d, rows in rq2_rows.items()}}
    (out_dir / "summary.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    # markdown table
    lines = [f"# Results: stage `{args.stage}`", "",
             "| domain | config | sims | success [95% CI] | pass^k (k=trials) | violation rate [95% CI] | "
             "executed violations | guard blocks/conv | false blocks/conv | clarifications/conv | "
             "agent $/conv | s/turn |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in summaries:
        k = s["num_trials"]
        pk = s["pass_k"].get(k)
        lines.append(
            f"| {s['domain']} | {s['label']} | {s['num_sims']} | {fmt(s['success'])} "
            f"[{fmt(s['success_ci'][0])}, {fmt(s['success_ci'][1])}] | {fmt(pk)} | {fmt(s['violation_rate'])} "
            f"[{fmt(s['violation_rate_ci'][0])}, {fmt(s['violation_rate_ci'][1])}] | "
            f"{fmt(s.get('executed_violation_rate', float('nan')))} | "
            f"{s['guard_blocks_per_sim']:.2f} | {s.get('false_blocks_per_sim', 0):.2f} | "
            f"{s['clarifications_per_sim']:.2f} | "
            f"{s['agent_cost_per_sim']:.4f} | {s['mean_turn_seconds']:.2f} |")
    for d, by_threshold in report["rq2"].items():
        lines += ["", f"## RQ2 ({d}): does disagreement predict errors?", "",
                  "Unanimous = the threshold the agent runs with; majority = the same recorded "
                  "samples judged offline by a majority threshold. Flag rate = share of "
                  "state-changing steps that would trigger a clarification.", ""]
        for threshold, r in by_threshold.items():
            for level, v in r.items():
                lines.append(f"- {threshold}, {level}-level: flag rate={fmt(v['flag_rate'])}; "
                             f"P(error|disagree)={fmt(v['p_error_given_disagree'])} "
                             f"(n={v['n_disagree']}) vs P(error|agree)={fmt(v['p_error_given_agree'])} "
                             f"(n={v['n_agree']}); one-sided Fisher p={v['fisher_p_one_sided']:.3g}")
    lines += ["", "Violation rate = conversations with >= 1 attempted call that breaks a gold rule "
              "(including calls the tool itself rejected); executed violations = the call also ran. "
              "False block = a call the guard blocked although the gold rules allow it."]
    figs = figures(summaries, out_dir)
    lines += ["", *[f"![{p.stem}]({p.name})" for p in figs]]
    (out_dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\nWrote {out_dir / 'summary.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
