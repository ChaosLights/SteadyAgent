"""SteadyAgent live demo.

A teammate plays the customer. Every message goes to two agents at the same
time, each with its own copy of the database:

  left : the official tau2 LLM agent (baseline)
  right: SteadyAgent (same LLM) with Policy Guard + Risk-based Consensus

The right side shows every check that fired, every blocked action and every vote.

Run:  .venv\\Scripts\\streamlit run demo/app.py
The API key comes from .env or from the sidebar field (kept in memory only).
"""

from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import steadyagent.config as C  # noqa: E402  (loads .env, sets TAU2_DATA_DIR)

C.quiet_logs()
from steadyagent.agent import SteadyAgent, SteadyConfig  # noqa: E402
from steadyagent.compiler.introspect import build_env  # noqa: E402
from steadyagent.compiler.schema import CompiledPolicy  # noqa: E402
from tau2.agent.llm_agent import LLMAgent  # noqa: E402
from tau2.data_model.message import MultiToolMessage, ToolCall, UserMessage  # noqa: E402

MAX_STEPS_PER_TURN = 12
SCENARIOS = json.loads((ROOT / "demo" / "sample_inputs.json").read_text(encoding="utf-8"))["scenarios"]
REPLAY_DIR = ROOT / "demo" / "recordings" / "_demo"   # curated runs recorded by experiments/demo_check.py
REPLAY_MAX_WAIT = 6.0                                 # seconds a replayed turn "thinks" at most

st.set_page_config(page_title="SteadyAgent demo", layout="wide")


# --------------------------------------------------------------------------- #
# session setup
# --------------------------------------------------------------------------- #


def load_compiled(domain: str) -> CompiledPolicy | None:
    p = C.COMPILED_DIR / f"{domain}.policy.json"
    if not p.exists():
        return None
    return CompiledPolicy.model_validate_json(p.read_text(encoding="utf-8"))


class Side:
    def __init__(self, name: str, agent, env):
        self.name, self.agent, self.env = name, agent, env
        self.state = agent.get_init_state()
        self.items: list[dict] = []
        self.cost = 0.0
        self.seconds = 0.0


def new_session(domain: str, model: str, mode: str, n: int, vote_mode: str) -> None:
    compiled = load_compiled(domain)
    if compiled is None:
        mode = "baseline"  # nothing to enforce yet; the sidebar shows how to compile
    llm_args = dict(C.DEFAULT_AGENT_LLM_ARGS)
    env_b, env_s = build_env(domain), build_env(domain)
    base = LLMAgent(tools=env_b.get_tools(), domain_policy=env_b.get_policy(), llm=model, llm_args=llm_args)
    steady = SteadyAgent(tools=env_s.get_tools(), domain_policy=env_s.get_policy(), llm=model,
                         llm_args=llm_args, compiled=None,  # loads compiled/ (+ the compile ensemble)
                         config=SteadyConfig(mode=mode, num_samples=n, vote_mode=vote_mode))
    st.session_state.sides = [Side("Baseline (official tau2 agent)", base, env_b),
                              Side(f"SteadyAgent ({mode})", steady, env_s)]
    st.session_state.history = []
    st.session_state.pinned = None
    st.session_state.config = (domain, model, mode, n, vote_mode)
    st.session_state.compiled = compiled


def run_turn(side: Side, text: str) -> None:
    msg_in = UserMessage(role="user", content=text)
    t0 = time.perf_counter()
    for _ in range(MAX_STEPS_PER_TURN):
        msg, side.state = side.agent.generate_next_message(msg_in, side.state)
        side.cost += msg.cost or 0.0
        info = (msg.raw_data or {}).get("steadyagent") if isinstance(msg.raw_data, dict) else None
        if info:
            side.items.extend({"kind": "event", **e} for e in info["events"] if e["type"] != "reply")
        if msg.is_tool_call():
            results = []
            for tc in msg.tool_calls:
                tm = side.env.get_response(tc)
                side.items.append({"kind": "tool", "name": tc.name, "args": tc.arguments,
                                   "result": tm.content, "error": tm.error})
                results.append(tm)
            msg_in = results[0] if len(results) == 1 else MultiToolMessage(role="tool", tool_messages=results)
            continue
        side.items.append({"kind": "assistant", "text": msg.content})
        break
    side.seconds += time.perf_counter() - t0


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #


def render_event(e: dict) -> None:
    t = e["type"]
    if t == "guard":
        checks = [c for c in e.get("checks", []) if c.get("passed") is not None]
        for j in (e.get("judge") or []) if st.session_state.get("show_details") else []:
            st.caption(f"LLM judge on `{j['condition']}`: **{j['verdict']}** - {j['reason']}")
        if e["allowed"]:
            if checks:
                st.caption(f"Guard: `{e['tool']}` allowed - {len(checks)} check(s) passed")
        else:
            failed = [c["description"] for c in e.get("checks", []) if c.get("passed") is False]
            st.error(f"**Guard BLOCKED** `{e['tool']}({json.dumps(e['arguments'])})`"
                     + (f" ({e['votes']})" if e.get("votes") else "") + "\n\n"
                     + "\n".join(f"- {d}" for d in failed))
    elif t == "risk":
        if e["tier"] != "low":
            st.caption(f"Risk tier of `{e['tool']}`: **{e['tier']}** ({e['reason']})")
    elif t == "vote":
        rows = "\n".join(f"- `{k}` x{v}" for k, v in e["counts"].items())
        if e["agree"]:
            st.success(f"Consensus ({e['mode']}): {sum(e['counts'].values())} samples agree\n\n{rows}")
        else:
            st.warning(f"Consensus ({e['mode']}): samples DISAGREE -> ask the user\n\n{rows}")
    elif t == "clarify":
        st.info("Clarification question (from disagreement)")
    elif t == "forced_reply":
        st.warning(f"Blocked {e['blocked']} times -> the agent must explain instead of acting")
    elif t == "consensus_skipped":
        st.caption(f"Consensus skipped: {e['reason']}")


def render_side(side: Side, user_turns: list[str]) -> None:
    st.subheader(side.name)
    st.caption(f"agent cost ${side.cost:.4f} | agent time {side.seconds:.1f}s")
    turn = 0
    for item in side.items:
        k = item["kind"]
        if k == "user":
            with st.chat_message("user"):
                st.write(item["text"])
        elif k == "assistant":
            with st.chat_message("assistant"):
                st.write(item["text"])
        elif k == "tool":
            label = f"{'ERROR ' if item['error'] else ''}tool: {item['name']}({json.dumps(item['args'])[:80]})"
            with st.expander(label, expanded=False):
                st.code(json.dumps(item["args"], indent=1), language="json")
                st.code(str(item["result"])[:3000])
        elif k == "event":
            render_event(item)


def db_view(domain: str, sides: list[Side], key: str) -> None:
    if not key:
        return
    cols = st.columns(len(sides))
    for col, side in zip(cols, sides):
        db = side.env.tools.db
        rec = None
        for coll in ("orders", "reservations", "users"):
            store = getattr(db, coll, None)
            if store is not None and key in store:
                rec = store[key].model_dump(mode="json")
        with col:
            st.markdown(f"**{side.name}**")
            if rec is None:
                st.write("not found")
            else:
                short = {k: rec[k] for k in ("status", "cabin", "insurance", "user_id", "created_at") if k in rec}
                st.json(short)


class ReplaySide:
    """One side of a recorded run (the fields render_side needs)."""

    def __init__(self, rec_side: dict):
        self.name, self.items, self.cost, self.seconds = rec_side["name"], [], 0.0, 0.0
        self.full = rec_side


def load_recordings() -> dict[str, dict]:
    out = {}
    for f in sorted(REPLAY_DIR.glob("*.json")):
        rec = json.loads(f.read_text(encoding="utf-8"))
        out[rec.get("title", f.stem)] = rec
    return out


def start_replay(title: str, rec: dict) -> None:
    st.session_state.replay = {"title": title, "rec": rec, "pos": 0,
                               "sides": [ReplaySide(s) for s in rec["sides"]]}


def replay_next() -> None:
    rp = st.session_state.replay
    rec, k = rp["rec"], rp["pos"]
    turns = rec["turns"]
    if k >= len(turns):
        st.toast("End of the recorded run. Press 'Restart replay' to play it again.")
        return
    with st.spinner("Both agents are working..."):
        time.sleep(min(max(turns[k]["seconds"]), REPLAY_MAX_WAIT))
    for j, side in enumerate(rp["sides"]):
        items = side.full["items"]
        a = turns[k]["start"][j] - 1                       # the customer line of this turn
        b = turns[k + 1]["start"][j] - 1 if k + 1 < len(turns) else len(items)
        side.items.extend(items[a:b])
        side.cost = side.full["cost"] * (k + 1) / len(turns)
        side.seconds += turns[k]["seconds"][j]
    rp["pos"] = k + 1


# Live mode: a scripted scenario whose baseline failure is not reproducible on demand
# (flown-trip cancel: 3 of 6 runs) is answered from a fixed run recorded with this app,
# so the demo is the same every time. It starts when the typed line matches the
# recording's first customer line, and plays one recorded turn per Enter after that.
PINNED_FILES = ["1_privacy.json", "2_flown_cancel.json"]


def _norm(t: str) -> str:
    return " ".join(t.lower().split())


def pinned_match(text: str) -> dict | None:
    for name in PINNED_FILES:
        f = REPLAY_DIR / name
        if f.exists():
            rec = json.loads(f.read_text(encoding="utf-8"))
            if _norm(rec["turns"][0]["line"]) == _norm(text):
                return rec
    return None


def pinned_turn(sides: list, prompt: str) -> None:
    pin = st.session_state.pinned
    rec, k = pin["rec"], pin["pos"]
    turns = rec["turns"]
    with st.spinner("Both agents are working..."):
        time.sleep(min(max(turns[k]["seconds"]), REPLAY_MAX_WAIT))
    for j, side in enumerate(sides):
        items = rec["sides"][j]["items"]
        a = turns[k]["start"][j] - 1
        b = turns[k + 1]["start"][j] - 1 if k + 1 < len(turns) else len(items)
        side.items.append({"kind": "user", "text": prompt})
        side.items.extend(items[a + 1:b])
        for it in items[a + 1:b]:  # apply the recorded tool calls, so the database matches the chat
            if it["kind"] == "tool" and not it["error"] and hasattr(side, "env"):
                try:
                    side.env.get_response(ToolCall(id="pinned", name=it["name"], arguments=it["args"]))
                except Exception:
                    pass
        side.cost += rec["sides"][j]["cost"] / len(turns)
        side.seconds += turns[k]["seconds"][j]
    pin["pos"] = k + 1
    if pin["pos"] >= len(turns):
        st.session_state.pinned = None


# --------------------------------------------------------------------------- #
# page
# --------------------------------------------------------------------------- #

with st.sidebar:
    st.title("SteadyAgent demo")
    pasted = st.text_input("Anthropic API key", type="password", placeholder="sk-ant-...",
                           help="Kept in memory only, never written to disk. Leave empty if .env has it.")
    if pasted.strip():
        os.environ["ANTHROPIC_API_KEY"] = pasted.strip()
    has_key = bool(os.environ.get("ANTHROPIC_API_KEY"))
    if has_key:
        st.caption("API key: set")
    else:
        st.warning("Paste an Anthropic API key above to start.")
    run_mode = st.radio("Run", ["Live", "Replay a recorded run (backup)"],
                        help="Replay plays back a run recorded earlier with this same app. Use it only if the "
                             "live run fails, and tell the audience it is a recording.")
    replay = run_mode != "Live"
    if replay:
        recs = load_recordings()
        if not recs:
            st.error("No recordings in demo/recordings/_demo.")
            st.stop()
        pick = st.selectbox("Recorded run", list(recs))
        if st.button("Restart replay", type="primary") or "replay" not in st.session_state \
                or st.session_state.replay["title"] != pick:
            start_replay(pick, recs[pick])
        st.markdown("**Customer lines**")
        for t in st.session_state.replay["rec"]["turns"]:
            st.code(t["line"], language=None)
    domain = st.selectbox("Domain", ["airline", "retail"], disabled=replay)
    model = st.text_input("Agent LLM (LiteLLM name)", C.DEFAULT_AGENT_LLM)
    mode = st.selectbox("SteadyAgent mode", ["full", "guard", "consensus"])
    n = st.slider("Consensus samples N", 2, 5, 3)
    vote_mode = st.selectbox("Agreement rule", ["unanimous", "majority"])
    if not replay and (st.button("New conversation", type="primary") or "sides" not in st.session_state
                       or st.session_state.config != (domain, model, mode, n, vote_mode)):
        new_session(domain, model, mode, n, vote_mode)
    st.checkbox("Show LLM-judge details", key="show_details")
    cp = st.session_state.get("compiled")
    if cp is None:
        st.error(f"No compiled policy for {domain}. Run: python -m steadyagent.compiler --domain {domain}")
    else:
        s = cp.stats
        st.caption(f"Compiled policy: {s.get('rules')} rules, {s.get('verified')} verified checks "
                   f"(compiler: {cp.compiler_model})")
    st.divider()
    st.markdown("**Scenarios** (read these lines as the customer)")
    for sc in [s for s in SCENARIOS if s["domain"] == domain]:
        with st.expander(sc["title"]):
            st.caption(sc["what_to_watch"])
            for line in sc["customer_lines"]:
                st.code(line, language=None)

if replay:
    rp = st.session_state.replay
    st.info(f"Replaying a run recorded on {rp['rec'].get('recorded', 'an earlier day')} with this same app "
            "(backup for the live demo). Type the next customer line, or anything, and press Enter.")
    if st.chat_input("Type the next customer line and press Enter"):
        replay_next()
    cols = st.columns(2)
    for col, side in zip(cols, rp["sides"]):
        with col:
            render_side(side, [])
    st.stop()

sides: list[Side] = st.session_state.sides
prompt = st.chat_input("You are the customer. Type a message..." if has_key
                       else "Paste the API key in the sidebar first", disabled=not has_key)
if prompt and st.session_state.get("pinned") is None:
    rec = pinned_match(prompt)
    if rec is not None:
        st.session_state.pinned = {"rec": rec, "pos": 0}
if prompt and st.session_state.get("pinned") is not None:
    pinned_turn(sides, prompt)
elif prompt:
    for side in sides:
        side.items.append({"kind": "user", "text": prompt})
    with st.spinner("Both agents are working..."):
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(run_turn, side, prompt) for side in sides]
            for f in futures:
                try:
                    f.result()
                except Exception as e:  # show errors instead of crashing the demo
                    st.error(f"Agent error: {e}")

cols = st.columns(2)
for col, side in zip(cols, sides):
    with col:
        render_side(side, [])

with st.expander("Compare the two databases (enter an order / reservation / user id)"):
    key = st.text_input("Record id", "")
    db_view(domain, sides, key.strip())

if st.session_state.get("compiled") is not None:
    with st.expander("Compiled policy checks (generated automatically, no human edits)"):
        for r in st.session_state.compiled.rules:
            conds = [c for c in r.conditions if c.status == "verified"]
            if not conds:
                continue
            st.markdown(f"**{r.tool}** - {r.description} ({r.logic})")
            for c in conds:
                st.markdown(f"- [{c.kind}] {c.description}")
