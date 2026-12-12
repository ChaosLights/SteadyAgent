"""Figures and numbers for the final report (report/figures/*.pdf).

Reads only files in results/ (no LLM calls):  python tools/make_report_figures.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42})
CONFIGS = ["Baseline", "Guard only", "Consensus only", "Full (unanimous)"]
COLORS = ["#8c8c8c", "#1f6f78", "#e0a23a", "#1d3557"]


def load(p: str):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def rq3_figure() -> None:
    summ = {(s["domain"], s["label"]): s for s in load("results/full/summary.json")["summaries"]}
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.3))
    for ax, (metric, ci_key, title) in zip(axes, [
        ("violation_rate", "violation_rate_ci", "Conversations with a policy violation"),
        ("success", "success_ci", "Task success"),
    ]):
        for di, dom in enumerate(["retail", "airline"]):
            for ci, cfg in enumerate(CONFIGS):
                s = summ[(dom, cfg)]
                x = di * 5 + ci
                v, (lo, hi) = s[metric] * 100, (s[ci_key][0] * 100, s[ci_key][1] * 100)
                ax.bar(x, v, color=COLORS[ci], width=0.85, label=cfg if di == 0 else None)
                ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], color="black", capsize=2, lw=0.8)
                ax.text(x, hi + 1.5, f"{v:.0f}", ha="center", fontsize=6.5)
        ax.set_xticks([1.5, 6.5], ["retail (80 conv.)", "airline (40 conv.)"])
        ax.set_ylabel("%")
        ax.set_title(title, fontsize=8.5)
    axes[0].set_ylim(0, 50)
    axes[1].set_ylim(0, 100)
    axes[0].legend(fontsize=6.5, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "rq3.pdf")
    plt.close(fig)


def rq1_figure() -> None:
    fig, ax = plt.subplots(figsize=(3.3, 1.9))
    names = ["run1", "run2", "run3", "ensemble (majority of 3)"]
    labels = ["Run 1", "Run 2", "Run 3", "Ensemble"]
    for di, (dom, path, col) in enumerate([("retail", "results/rq1/retail_runs.json", "#1f6f78"),
                                           ("airline", "results/rq1/airline_runs_judge.json", "#e0a23a")]):
        d = load(path)
        for i, n in enumerate(names):
            c = d[n]["confusion"]
            err = c["fp"] + c["fn"]
            x = i + (di - 0.5) * 0.38
            ax.bar(x, err, width=0.38, color=col, label=dom if i == 0 else None)
            ax.text(x, err + 0.6, str(err), ha="center", fontsize=6.5)
    ax.set_xticks(range(4), labels)
    ax.set_ylabel("wrong decisions (FP + FN)")
    ax.legend(frameon=False, fontsize=6.5)
    fig.tight_layout()
    fig.savefig(OUT / "rq1.pdf")
    plt.close(fig)


def box(ax, x, y, w, h, text, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.05",
                                fc=fc, ec="#333333", lw=0.7))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=5.5)


def arrow(ax, a, b, text=None, offset=(0, 0.06)):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=7, lw=0.7, color="#333333"))
    if text:
        ax.text((a[0] + b[0]) / 2 + offset[0], (a[1] + b[1]) / 2 + offset[1], text, ha="center",
                fontsize=5.8, color="#444444")


def architecture_figure() -> None:
    fig, ax = plt.subplots(figsize=(7.0, 2.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    off, run = "#eef3f4", "#fdf3e1"
    ax.text(0.05, 3.2, "Offline, once per domain", fontsize=7, weight="bold")
    box(ax, 0.05, 1.95, 1.9, 1.05, "policy text\ntool schemas\nsample DB records", "white")
    box(ax, 2.7, 1.95, 3.3, 1.05, "LLM compiler, 3 independent runs\nA profile + risk    B extract rules\nC ground + codegen    D tests\nE validate    E' repair once", off)
    box(ax, 6.75, 1.95, 2.4, 1.05, "compiled policy\nrules = tool + AND/OR\nconditions (verified only)", off)
    arrow(ax, (1.95, 2.47), (2.7, 2.47))
    arrow(ax, (6.0, 2.47), (6.75, 2.47))
    ax.text(0.05, 1.55, "Runtime, every agent turn", fontsize=7, weight="bold")
    box(ax, 0.05, 0.1, 1.9, 1.1, "same LLM and prompt\nas the baseline:\nproposes next step", "white")
    box(ax, 2.7, 0.1, 2.5, 1.1, "Policy Guard\n(2-of-3 vote over runs)\nblocked: reason fed back,\nretry up to 3, else explain", run)
    box(ax, 5.95, 0.1, 1.7, 1.1, "risk tier\n(+ session\nescalation)", run)
    box(ax, 8.4, 0.1, 1.9, 1.1, "high risk: 3 samples\nagree: execute\ndisagree: ask user", run)
    box(ax, 10.75, 0.1, 1.2, 1.1, "tau2 env\nexecutes\nthe call", "white")
    arrow(ax, (1.95, 0.65), (2.7, 0.65), "call", (0, 0.17))
    arrow(ax, (5.2, 0.65), (5.95, 0.65), "pass", (0, 0.17))
    arrow(ax, (7.65, 0.65), (8.4, 0.65), "high", (0, 0.17))
    arrow(ax, (10.3, 0.65), (10.75, 0.65))
    arrow(ax, (7.95, 1.95), (3.95, 1.2))
    fig.savefig(OUT / "architecture.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    rq3_figure()
    rq1_figure()
    architecture_figure()
    for n in ("retail_runs.json", "airline_runs_judge.json"):
        d = load(f"results/rq1/{n}")
        for k, v in d.items():
            c = v["confusion"]
            print(n, k, c, f"P={v['precision']:.3f} R={v['recall']:.3f} F1={v['f1']:.3f}")
    print("wrote", sorted(p.name for p in OUT.glob("*.pdf")))
