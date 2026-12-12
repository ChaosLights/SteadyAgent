"""Metrics over tau2 result files.

success      : reward == 1 (tau2 final-DB-state + communication checks)
pass^k       : per task, C(c, k) / C(n, k); averaged over tasks (tau-bench definition)
violations   : executed calls that break a gold rule (reference checker) (replayed on a
               fresh environment, checked against the DB state right before each call)
clarification: consensus-triggered clarification questions per conversation
cost/latency : agent cost from token usage, agent seconds per turn

Ground-truth task annotations are used only here (offline), never at runtime.
"""

from __future__ import annotations

import json
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean
from typing import Any, Optional

import steadyagent.config as C
from steadyagent.eval.gold import AUTH_TOOLS, CHECKERS, GoldContext
from steadyagent.runtime.consensus import normalize_args


# --------------------------------------------------------------------------- #
# loading
# --------------------------------------------------------------------------- #


def simulations_dir() -> Path:
    import os

    return Path(os.environ["TAU2_DATA_DIR"]) / "simulations"


def load_results(path_or_name: str | Path):
    from tau2.data_model.simulation import Results

    p = Path(path_or_name)
    if not p.exists():
        p = simulations_dir() / str(path_or_name)
    if p.is_dir() and (p / "results.json").exists():
        p = p / "results.json"
    return Results.load(p)


# --------------------------------------------------------------------------- #
# reliability
# --------------------------------------------------------------------------- #


def is_success(sim) -> bool:
    r = sim.reward_info.reward if sim.reward_info else 0.0
    return r is not None and r >= 1 - 1e-6


def pass_hat_k(n: int, c: int, k: int) -> float:
    if n < k:
        return float("nan")
    return math.comb(c, k) / math.comb(n, k)


def per_task_successes(results) -> dict[str, list[bool]]:
    out: dict[str, list[bool]] = defaultdict(list)
    for sim in results.simulations:
        out[sim.task_id].append(is_success(sim))
    return out


def pass_k_table(results, max_k: Optional[int] = None) -> dict[int, float]:
    per = per_task_successes(results)
    n_min = min(len(v) for v in per.values())
    max_k = max_k or n_min
    return {k: mean(pass_hat_k(len(v), sum(v), k) for v in per.values()) for k in range(1, max_k + 1)}


def bootstrap_ci(per_task: dict[str, list[bool]], stat, n_boot: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% CI by resampling tasks (trials stay grouped with their task)."""
    rng = random.Random(seed)
    keys = list(per_task)
    vals = []
    for _ in range(n_boot):
        sample = [per_task[rng.choice(keys)] for _ in keys]
        vals.append(stat(sample))
    vals.sort()
    return vals[int(0.025 * n_boot)], vals[int(0.975 * n_boot) - 1]


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


# --------------------------------------------------------------------------- #
# violations (gold replay)
# --------------------------------------------------------------------------- #


def _uid_from_content(content: Any) -> Optional[str]:
    s = str(content or "").strip()
    try:
        v = json.loads(s)
        if isinstance(v, str):
            return v
    except (json.JSONDecodeError, ValueError):
        pass
    return s.strip('"') if s and " " not in s else None


def replay_violations(domain: str, task, sim, block_labels: Optional[list] = None) -> list[dict]:
    """Replay the executed tool calls and check each one with the gold checker.

    If ``block_labels`` is a list, every call the guard BLOCKED is also checked with
    the gold rules in the state where it was proposed, and a label is appended:
    a block of a call the gold rules allow is a false block (over-blocking)."""
    from tau2.data_model.message import AssistantMessage, ToolMessage, UserMessage
    from tau2.registry import registry

    env = registry.get_env_constructor(domain)()
    init = task.initial_state
    env.set_state(
        initialization_data=init.initialization_data if init else None,
        initialization_actions=init.initialization_actions if init else None,
        message_history=(init.message_history or []) if init else [],
    )
    check = CHECKERS[domain]
    auth = AUTH_TOOLS[domain]
    g = GoldContext()
    last_agent_text = ""
    found: list[dict] = []
    for idx, m in enumerate(sim.messages or []):
        if isinstance(m, UserMessage):
            if m.content:
                g.agent_text_before_last_user = last_agent_text if g.agent_spoke_since_last_user else ""
                g.last_user_text = m.content
                g.user_texts.append(m.content)
                g.agent_spoke_since_last_user = False
            continue
        if isinstance(m, ToolMessage):
            continue
        if not isinstance(m, AssistantMessage):
            continue
        if block_labels is not None and isinstance(m.raw_data, dict) and "steadyagent" in m.raw_data:
            for e in m.raw_data["steadyagent"].get("events", []):
                if e.get("type") != "guard" or e.get("allowed", True):
                    continue
                try:
                    gold = check(e["tool"], e.get("arguments") or {}, env.tools.db, g)
                except Exception as ex:
                    gold = [f"<gold checker error: {ex}>"]
                block_labels.append({"task_id": sim.task_id, "trial": sim.trial, "turn": idx,
                                     "tool": e["tool"], "arguments": e.get("arguments"),
                                     "false_block": not gold, "gold_violations": gold,
                                     "failed": [c["condition_id"] for c in e.get("checks", [])
                                                if c.get("passed") is False]})
        if m.content and not m.tool_calls:
            last_agent_text = m.content
            g.agent_spoke_since_last_user = True
            continue
        for tc in m.tool_calls or []:
            try:
                violations = check(tc.name, tc.arguments or {}, env.tools.db, g)
            except Exception as e:  # checker bug must not crash the analysis
                violations = [f"<gold checker error: {e}>"]
            resp = env.get_response(tc)
            ok = not resp.error
            g.executed.append((tc.name, tc.arguments, ok))
            if ok and tc.name in auth:
                src = auth[tc.name]
                uid = _uid_from_content(resp.content) if src == "result" else (tc.arguments or {}).get(src[4:])
                if uid and g.auth_user is None:
                    g.auth_user = uid
            if violations:
                found.append({"turn": idx, "tool": tc.name, "arguments": tc.arguments,
                              "executed_ok": ok, "violations": violations})
    return found


# --------------------------------------------------------------------------- #
# SteadyAgent internals saved in raw_data
# --------------------------------------------------------------------------- #


def steady_events(sim) -> list[dict]:
    from tau2.data_model.message import AssistantMessage

    ev = []
    for m in sim.messages or []:
        if isinstance(m, AssistantMessage) and isinstance(m.raw_data, dict) and "steadyagent" in m.raw_data:
            for e in m.raw_data["steadyagent"].get("events", []):
                ev.append(e)
    return ev


def agent_cost_and_tokens(sim, model: str) -> dict:
    from tau2.data_model.message import AssistantMessage

    pt = ct = cr = cw = 0
    cost = 0.0
    secs = []
    for m in sim.messages or []:
        if isinstance(m, AssistantMessage):
            info = m.raw_data.get("steadyagent") if isinstance(m.raw_data, dict) else None
            # SteadyAgent turns carry the usage of ALL their internal calls
            u = (info or {}).get("usage") or m.usage or {}
            p, c = int(u.get("prompt_tokens") or 0), int(u.get("completion_tokens") or 0)
            r, w = int(u.get("cache_read_tokens") or 0), int(u.get("cache_write_tokens") or 0)
            pt += p
            ct += c
            cr += r
            cw += w
            # SteadyAgent turns already priced every internal call separately
            cost += m.cost if (info and m.cost is not None) else C.cost_from_usage(model, p, c, r, w)
            if m.generation_time_seconds is not None:
                secs.append(m.generation_time_seconds)
    return {"prompt_tokens": pt, "completion_tokens": ct,
            "cache_read_tokens": cr, "cache_write_tokens": cw,
            "cost": cost,
            "mean_turn_seconds": mean(secs) if secs else float("nan"),
            "agent_turns": len(secs)}


def matches_gt_action(name: str, arguments: dict, task) -> bool:
    """Does an executed call match one of the task's ground-truth actions? (offline only)"""
    crit = task.evaluation_criteria
    for a in (crit.actions if crit and crit.actions else []):
        if a.name != name:
            continue
        keys = a.compare_args if getattr(a, "compare_args", None) else list((a.arguments or {}).keys())
        want = normalize_args({k: (a.arguments or {}).get(k) for k in keys})
        got = normalize_args({k: (arguments or {}).get(k) for k in want})  # free text dropped on both sides
        if want == got:
            return True
    return False


# --------------------------------------------------------------------------- #
# summary of one run
# --------------------------------------------------------------------------- #


def summarize_run(results, domain: str, label: str, model: str = C.DEFAULT_AGENT_LLM,
                  with_violations: bool = True) -> dict:
    tasks = {t.id: t for t in results.tasks}
    sims = results.simulations
    per = per_task_successes(results)
    n_trials = min(len(v) for v in per.values()) if per else 0
    pk = pass_k_table(results) if per else {}
    succ = [is_success(s) for s in sims]

    def avg_success(sample):
        return mean(x for v in sample for x in v)

    ci = bootstrap_ci(per, avg_success) if per else (float("nan"), float("nan"))
    k_max = n_trials

    def pk_stat(sample):
        return mean(pass_hat_k(len(v), sum(v), k_max) for v in sample)

    ci_pk = bootstrap_ci(per, pk_stat) if per and k_max >= 1 else (float("nan"), float("nan"))

    viol_sims = viol_calls = calls = exec_viol_sims = 0
    viol_examples = []
    labels: list[dict] = []
    blocks = forced = clar = votes = vote_disagree = 0
    costs, secs = [], []
    tok_in = tok_cached = 0
    for s in sims:
        ev = steady_events(s)
        blocks += sum(1 for e in ev if e["type"] == "guard" and not e.get("allowed", True))
        forced += sum(1 for e in ev if e["type"] == "forced_reply")
        clar += sum(1 for e in ev if e["type"] == "clarify")
        vs = [e for e in ev if e["type"] in ("vote",)]
        votes += len(vs)
        vote_disagree += sum(1 for e in vs if not e.get("agree"))
        ct = agent_cost_and_tokens(s, model)
        costs.append(ct["cost"])
        tok_in += ct["prompt_tokens"]
        tok_cached += ct["cache_read_tokens"]
        secs.append(ct["mean_turn_seconds"])
        if with_violations and s.task_id in tasks:
            try:
                v = replay_violations(domain, tasks[s.task_id], s, labels)
            except Exception as e:
                v = [{"tool": "<replay failed>", "violations": [str(e)]}]
            calls += sum(len(m.tool_calls or []) for m in (s.messages or [])
                         if getattr(m, "role", "") == "assistant")
            viol_calls += len(v)
            if any(x.get("executed_ok") for x in v):
                exec_viol_sims += 1
            if v:
                viol_sims += 1
                if len(viol_examples) < 20:
                    viol_examples.append({"task_id": s.task_id, "trial": s.trial, "violations": v})
    n = len(sims)
    vr_ci = wilson(viol_sims, n)
    return {
        "label": label, "domain": domain, "num_sims": n, "num_tasks": len(per), "num_trials": n_trials,
        "success": mean(succ) if succ else float("nan"), "success_ci": ci,
        "pass_k": pk, "pass_k_max_ci": ci_pk,
        "violation_rate": viol_sims / n if n else float("nan"), "violation_rate_ci": vr_ci,
        "violating_calls": viol_calls, "tool_calls": calls,
        "executed_violation_rate": exec_viol_sims / n if n else float("nan"),
        "executed_violation_rate_ci": wilson(exec_viol_sims, n),
        "blocks_labeled": len(labels),
        "false_blocks": sum(x["false_block"] for x in labels),
        "false_blocks_per_sim": sum(x["false_block"] for x in labels) / n if n else 0,
        "sims_with_false_block": len({(x["task_id"], x["trial"]) for x in labels if x["false_block"]}),
        "false_block_examples": [x for x in labels if x["false_block"]][:40],
        "guard_blocks_per_sim": blocks / n if n else 0, "forced_replies": forced,
        "clarifications_per_sim": clar / n if n else 0, "votes": votes, "vote_disagreements": vote_disagree,
        "agent_cost_per_sim": mean(costs) if costs else float("nan"),
        "agent_cost_total": sum(costs),
        "cache_read_share": tok_cached / tok_in if tok_in else 0.0,
        "mean_turn_seconds": mean([x for x in secs if x == x]) if secs else float("nan"),
        "violation_examples": viol_examples,
    }


def rq2_observations(results, domain: str) -> list[dict]:
    """Rows for RQ2: one per state-changing proposal in observation mode."""
    tasks = {t.id: t for t in results.tasks}
    rows = []
    for s in results.simulations:
        task = tasks.get(s.task_id)
        success = is_success(s)
        for e in steady_events(s):
            if e["type"] != "observe_vote":
                continue
            key = e["executed_key"]
            name = key.split("(", 1)[0]
            args_json = key[len(name) + 1:-1] if "(" in key else "{}"
            try:
                args = json.loads(args_json)
            except json.JSONDecodeError:
                args = {}
            correct = matches_gt_action(name, args, task) if task else None
            counts = list(e["counts"].values())
            rows.append({"task_id": s.task_id, "trial": s.trial, "tool": name, "agree": e["agree"],
                         # the same N samples judged by a majority threshold (offline)
                         "majority_agree": max(counts) * 2 > sum(counts),
                         "num_distinct": len(e["counts"]), "step_error": (correct is False),
                         "task_success": success})
    return rows
