# Architecture and design decisions

## 1. Where SteadyAgent sits in tau2

tau2 runs a conversation between an **agent** (`HalfDuplexAgent.generate_next_message`), an **LLM
user simulator**, and an **environment** that executes tool calls on a database. The evaluator
replays the executed calls and compares the final database with the gold database.

SteadyAgent subclasses tau2's `LLMAgent` and keeps the same system prompt (instructions + policy)
and the same LiteLLM call. All extra work happens **inside one agent turn**:

```
generate_next_message(message, state):
    update conversation tracker (user text, tool results, auth)
    loop:
        proposal = LLM(history)                      # same call as the baseline
        if text: return it
        guard.check(every tool call)                 # reads included
            blocked -> append (proposal, feedback) to the agent's private history
                       retry (<= 3), then force a text reply (explain / offer alternative)
        if consensus and risk(call) >= high:
            sample N-1 more proposals in parallel, normalize, vote
            agree    -> return the call (orchestrator executes it)
            disagree -> return a clarification question
        return proposal
```

The orchestrator only sees the final message of each turn, so blocked calls never reach the
database. Everything that happened inside the turn (checks, votes, costs) is stored in
`AssistantMessage.raw_data["steadyagent"]`, so it is saved with the tau2 results and the analysis can
read it later. The message `cost`/`usage` fields hold the **sum of all internal LLM calls**, so the
cost comparison with the baseline is fair.

## 2. Compiled policy format

```
CompiledPolicy
  profile.auth_tools   {tool: "result" | "arg:<param>"}   # how identity is established
  risks[]              tool, changes_state, reversible, involves_money -> tier low/medium/high
  rules[]              one tool, logic all|any, fetch[], conditions[]
    fetch              read-only tool + argument expressions (+ optional foreach)
    condition          kind data|conversation|llm, uses[], description, policy_quote,
                       code "def <id>(args, data, ctx) -> bool", status verified|unverified|llm
```

Several rules on a tool are ANDed, and each rule is all/any over its conditions. Together this is
conjunctive normal form, which covers policies such as airline cancellation ("any of: booked within
24h, airline cancelled, business, insured").

**Multi-source conditions.** A condition can read both data and conversation facts (e.g. "the
order belongs to the verified user"). Its `kind` is the primary source; `uses` lists all sources.

**Conversation facts** come from a fixed vocabulary maintained by `runtime/context.py`:
`verified_user_id`, `user_confirmed`, `confirmation_mentions(*ids)`, `user_mentioned(*values)`,
`times_executed(tool, **args)`. Compiled code never parses chat text itself.

## 3. Compiler pipeline (no human edits)

| Stage | LLM? | Output |
|---|---|---|
| A. profile | yes | auth tools; risk labels for every tool (from descriptions only) |
| B. extract (per tool) | yes | rules → atomic typed conditions with the policy quote |
| C. ground + codegen (per tool) | yes | fetch specs + pure check functions; the prompt includes return schemas and real sample records, so field names and value spellings are grounded |
| D. tests (per tool) | yes | should-pass / should-block unit tests on real record ids + field patches |
| E. validate | no | AST whitelist; execution on real fetched records; field-existence check (`StrictDict` raises on unknown fields); tests |
| E'. repair (once) | yes | fixes failing code / fetches, or flags wrong tests |

**Compile ensemble.** Compiling the same policy twice with Haiku gives different mistakes: an extra
condition in one run, an unverified check in another. We therefore compile each domain k = 3 times
independently (`compiled/runs/<domain>/runK/`). At runtime, `EnsembleGuard` blocks a call only if
at least 2 of the 3 guards block it, and the feedback comes from a blocking guard. Profile and risk
labels come from run 1. No gold labels are used in compiling or in the vote.

Checks that are still failing stay `unverified` and are **not enforced**. This fail-safe direction
avoids over-blocking from broken checks. The gold rules (a reference checker written separately from the compiler) are used only to measure
accuracy (RQ1).

Security: compiled code runs with a whitelist of builtins, no imports, no attribute access except a
few read-only methods, no while-loops, no try/except. See `sandbox.py` and the tests.

## 4. Runtime decisions

- **Fail open on missing records.** If a fetched record is missing, the check returns True (or
  raises and is recorded as "not evaluated"). The tool itself reports "not found". The guard only
  blocks real violations.
- **"llm" conditions.** Conditions that code cannot decide (e.g. "the stated reason is covered by
  the travel insurance") are advisory by default. When one is *decisive*, meaning it sits in an
  `any` rule whose code alternatives all failed, a small Haiku judge (`runtime/llm_judge.py`) sees
  the condition, the fetched records and the user's messages, and answers holds / violated /
  unknown. Only "violated" blocks. This closes the fail-open gap of `any` rules (in airline
  cancellation, without the judge an ineligible economy booking with no insurance was allowed)
  and costs one call only in these rare cases.
- **Reads: privacy checks only.** Every call is checked, reads included. On tools that do not
  change state (risk profile), the guard enforces identity/ownership checks (code that reads
  `ctx.verified_user_id`) and data checks, but not process checks (`user_mentioned`,
  `confirmation_mentions`, ...). Process checks guard state changes. On reads they only blocked
  harmless lookups.
- **The identity step cannot require identity.** While nobody is verified, a call to an
  `arg:<param>` identity tool (airline `get_user_details`) is checked as if `<param>` were the
  verified user. Without this, a compiled "user must be verified" rule on the identity tool itself
  would deadlock the agent. After verification the normal checks apply, so the agent cannot switch
  to another user. When a call is blocked before verification, the feedback names the identity
  tool(s).
- **Feedback, not hard stops.** Following Summers et al., a blocked call returns the specific failed
  condition so the agent can fix the problem (authenticate, look up, ask for confirmation).
- **User agreement for alternatives.** The feedback tells the agent not to switch to a different
  action than the one the user requested without agreement. The confirmation check
  (`confirmation_mentions(id)`) makes the user's "yes" bind to the action the agent just described.
- **Risk escalation.** The tier rises to high when an identical state change already ran or the same
  object was already changed in this session.
- **Consensus normalization.** The tool name plus canonical arguments: lowercased and stripped
  strings, rounded numbers, sorted lists, and parallel lists (`item_ids`/`new_item_ids`) sorted
  jointly. Free-text arguments (6 or more words) are ignored. A text reply is its own option
  ("talk instead of act").
- **Clarification limit.** At most 2 consensus clarifications per tool per conversation, then the
  agent proceeds. This prevents loops.
- **Observation mode (RQ2).** It behaves exactly like the baseline. For every state-changing proposal
  it also samples N-1 alternatives and records agreement, but never changes what is executed.

## 5. Model settings

Claude Haiku 5.5 through LiteLLM (`anthropic/claude-haiku-5-5`) for the agent, the user
simulator, the compiler, the runtime judge and tau2's natural-language-assertion grader (tau2's
default grader is an OpenAI model; `run.py` points the same grader prompt at Haiku for every
configuration, so comparisons are fair, but absolute numbers can differ slightly from the official
leaderboard), with no temperature (the model rejects non-default sampling parameters) and thinking
disabled (lower latency and cost for the live demo). Consensus diversity comes from default sampling.
The compiler also uses Claude Haiku 5.5 (cheapest model; adaptive thinking left on) through the
Anthropic SDK with structured outputs (`messages.parse`).
