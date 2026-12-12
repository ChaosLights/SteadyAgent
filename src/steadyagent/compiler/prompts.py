"""Prompts for the offline policy compiler. Domain-agnostic on purpose: nothing
here mentions retail or airline, so the same compiler can be tested for
transfer to a new domain."""

CTX_API = """\
Conversation facts available to checks (object `ctx`, maintained by a tracker):
- ctx.verified_user_id -> str or None. The user id established by the domain's
  identity step (authentication tool). None until the user is authenticated.
- ctx.user_confirmed -> bool. True if the latest user message is an explicit "yes"
  to the action the agent described right before it.
- ctx.confirmation_mentions(*values) -> bool. True if the user confirmed AND the
  agent message they said "yes" to mentions every given value (e.g. the order id).
- ctx.user_mentioned(*values) -> bool. True if every value is grounded in what the
  user provided: the user said it (literally or through the display name of an id
  seen in tool outputs, e.g. "PayPal" for 'paypal_7644869'), or the user said "yes"
  to an agent message listing it, or it is a descriptive value (not a number or id) from a
  record looked up in this conversation (e.g. an airport of the user's reservation). Values may be lists:
  every element must be grounded. Use it for values the agent must not invent.
- ctx.times_executed(tool_name, **arg_filters) -> int. How many times a tool was
  already executed successfully in this conversation with matching arguments.
- ctx.executed_tools -> list[str]. Names of tools executed so far."""

SANDBOX_RULES = """\
Code rules (enforced by a validator; violations are rejected):
- Exactly one function: def <condition_id>(args, data, ctx): ... return <bool>
- `args`  = dict of the guarded call's arguments (use args["x"] or args.get("x")).
- `data`  = dict of fetched records: data["<fetch name>"] is the JSON form of the
  read tool's output (dicts/lists/str), or a list of those when the fetch uses
  `foreach`. A record is None if it could not be fetched.
- No imports, no while loops, no try/except, no lambdas, no nested functions, no
  attribute access except these methods: get keys values items count index lower
  upper strip lstrip rstrip startswith endswith split replace join isdigit, and the
  ctx API above.
- Allowed builtins: len any all sum min max abs round str int float bool set list
  dict tuple sorted range enumerate zip isinstance.
- Only use field names that exist in the read tools' return schemas / sample records.
- If a record you need is None (not found), return True: the tool itself reports
  missing records, the guard only blocks real policy violations.
- Compare strings exactly as they appear in the records (look at the samples)."""

PROFILE_SYSTEM = """\
You analyse the policy and tools of a tool-using customer-service agent. Answer
only from the given policy and tool descriptions."""

PROFILE_USER = """\
<policy>
{policy}
</policy>
<tools>
{tools}
</tools>

Tasks:
1. auth_tools: which tools establish the identity of the user the agent may serve?
   For each, say where the verified user id comes from: "result" (the tool returns
   the user id) or "arg:<param>" (the user id is the value of that argument and a
   successful call confirms the user exists). List only tools the policy treats as
   the identity step.
2. risks: for EVERY tool, from its description: changes_state (does it create,
   update or delete stored data, or start an external process such as a transfer
   or refund?), reversible (can the change be undone later by the agent?),
   involves_money (payments, refunds, charges, certificates, price differences),
   and a one-sentence rationale."""

EXTRACT_SYSTEM = """\
You are a policy compiler. You turn a natural-language business policy into
precise, atomic preconditions for ONE tool of a customer-service agent. You never
invent rules that are not in the policy."""

EXTRACT_USER = """\
<policy>
{policy}
</policy>
<all_tools>
{tool_list}
</all_tools>
<target_tool>
{tool}
</target_tool>
{ctx_api}

List every rule in the policy that must hold BEFORE the agent may call
`{tool_name}`. Include general rules that apply to this tool too (e.g.
authentication, serving only the authenticated user and their own records,
explicit confirmation before actions that update the database).

For each rule:
- logic "all" (every condition must hold) or "any" (at least one must hold; use it
  only when the policy lists alternatives such as "if any of the following is true").
- conditions: atomic checks. For each condition choose kind:
  * "data": decidable from the call arguments plus records that read-only tools
    can fetch (statuses, owners, balances, membership, dates, cabin ...).
  * "conversation": decidable from the conversation facts listed above
    (authentication, explicit yes, what the user mentioned).
  * "llm": not decidable by code (judgement, wording, what the agent should say
    or remind, information the tracker cannot see).
  Set `uses` to every source the condition reads (["data"], ["conversation"] or
  both). Write `description` as a short instruction the agent can act on when the
  condition fails, e.g. "The order status must be 'pending' (it is checked from
  get_order_details)". Quote the policy sentence in policy_quote.
- ids: snake_case, unique, prefixed with the tool name.
Do not include rules about the agent's message format or about what happens
after the call. If the policy puts no restriction on this tool, return an empty
list."""

CODEGEN_SYSTEM = """\
You are a policy compiler back-end. You ground policy conditions in real data
fields and emit small, pure Python check functions. You are precise about field
names and string values."""

CODEGEN_USER = """\
<target_tool>
{tool}
</target_tool>
<rules>
{rules}
</rules>
<read_only_tools>
{read_tools}
</read_only_tools>
<sample_records>
{samples}
</sample_records>
{ctx_api}

{sandbox_rules}

For each rule:
1. fetch: the read-only tool calls that provide the records its data conditions
   need. Each fetch has a name (variable in `data`), a tool, and args given as
   Python expressions over args / ctx / data (earlier fetches) - e.g.
   {{"param": "order_id", "expr": "args['order_id']"}}. Use foreach (an iterable
   expression, element bound to `item`) to fetch one record per list element.
   Only use read-only tools listed above. Rules with only conversation conditions
   need no fetch.
2. code: for every condition of kind "data" or "conversation", a function named
   exactly as the condition id that returns True when the condition HOLDS (the
   call is allowed) and False when it is violated. Skip "llm" conditions.
Ground every policy term in real fields: check the return schemas and the sample
records for the exact field names and value spellings."""

TESTS_SYSTEM = """\
You write unit tests for policy check functions. Tests use REAL record ids from
the samples so that records can be fetched; you then edit fields with patches to
create the situation you want."""

TESTS_USER = """\
<target_tool>
{tool}
</target_tool>
<compiled_rules>
{compiled}
</compiled_rules>
<sample_records>
{samples}
</sample_records>
{ctx_api}

Write tests for every condition that has code: at least one "pass" test (the
condition holds, expected result True) and at least one "block" test (the
condition is violated, expected result False). Each test gives:
- condition_id
- args_json: JSON object of call arguments using REAL ids from the samples.
- ctx: verified_user_id (string or null), user_confirmed (bool),
  confirmation_text (the agent message the user said yes to; include the ids
  the action is about when the user confirmed), user_texts (list of user messages).
- patches: edits applied to fetched records before the check runs: fetch_name,
  path (dot-separated keys; integer parts index lists, e.g. "items.0.price"), and
  value_json (JSON value). Only patch fields that exist in the samples.
- expect: "pass" or "block".
Base the expectation on the POLICY meaning, not on the code."""

REPAIR_USER = """\
Some compiled checks for tool `{tool_name}` failed automatic validation.
<target_tool>
{tool}
</target_tool>
<rules_with_code>
{compiled}
</rules_with_code>
<failures>
{failures}
</failures>
<sample_records>
{samples}
</sample_records>
{ctx_api}

{sandbox_rules}

Fix the problems. Return corrected code for each failing condition (same
function name), corrected fetch lists for rules whose fetches are wrong, and the
names of tests that are themselves wrong (their expectation contradicts the
policy, or they patch fields that do not exist); wrong tests are discarded."""
