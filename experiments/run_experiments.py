"""Run one experiment stage from experiments/config.yaml.

    python experiments/run_experiments.py --stage pilot            # prints plan + cost estimate
    python experiments/run_experiments.py --stage pilot --yes      # runs it
    python experiments/run_experiments.py --stage pilot --yes --only retail:steady_full

Each (domain, agent) pair is one tau2 run saved as
    third_party/tau2-bench/data/simulations/steady_<stage>_<domain>_<agent>/
Runs are resumable (tau2 --auto-resume).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

TASK_COUNTS = {"retail": {"test": 40, "train": 74, "base": 114},
               "airline": {"test": 20, "train": 30, "base": 50}}


def run_name(stage: str, domain: str, agent: str) -> str:
    return f"steady_{stage}_{domain}_{agent}"


def plan(cfg: dict, stage: str, only: list[str] | None):
    st = cfg["stages"][stage]
    jobs = []
    for d in st["domains"]:
        for a in st["agents"]:
            if only and f"{d}:{a}" not in only:
                continue
            n_tasks = st["num_tasks"] or TASK_COUNTS[d][st["split"]]
            jobs.append({"domain": d, "agent": a, "split": st["split"], "num_tasks": st["num_tasks"],
                         "n_tasks": n_tasks, "num_trials": st["num_trials"], "name": run_name(stage, d, a)})
    return jobs


def command(cfg: dict, job: dict) -> list[str]:
    cmd = [sys.executable, "-m", "steadyagent.run", "run",
           "--domain", job["domain"], "--agent", job["agent"],
           "--agent-llm", cfg["agent_llm"], "--agent-llm-args", json.dumps(cfg["agent_llm_args"]),
           "--user-llm", cfg["user_llm"], "--user-llm-args", json.dumps(cfg["user_llm_args"]),
           "--task-split-name", job["split"], "--num-trials", str(job["num_trials"]),
           "--max-concurrency", str(cfg["max_concurrency"]), "--save-to", job["name"],
           "--auto-resume", "--log-level", "WARNING"]
    if job["num_tasks"]:
        cmd += ["--num-tasks", str(job["num_tasks"])]
    return cmd


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(ROOT / "experiments" / "config.yaml"))
    ap.add_argument("--stage", required=True)
    ap.add_argument("--only", nargs="*", help="domain:agent pairs to run")
    ap.add_argument("--yes", action="store_true", help="actually run (otherwise only print the plan)")
    args = ap.parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    jobs = plan(cfg, args.stage, args.only)
    est = 0.0
    print(f"Stage '{args.stage}': {len(jobs)} runs")
    for j in jobs:
        sims = j["n_tasks"] * j["num_trials"]
        c = sims * cfg["est_cost_per_sim"].get(j["agent"], 0.03)
        est += c
        print(f"  {j['name']:<50} {sims:>4} sims  ~${c:.2f}")
    print(f"Estimated total cost (agent + user simulator): ~${est:.2f}")
    if not args.yes:
        print("Dry run. Add --yes to start.")
        return 0
    for j in jobs:
        cmd = command(cfg, j)
        print("\n>>>", " ".join(cmd[:8]), "...", j["name"], flush=True)
        env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        r = subprocess.run(cmd, cwd=str(ROOT), env=env)
        if r.returncode != 0:
            print(f"!!! run {j['name']} exited with {r.returncode}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
