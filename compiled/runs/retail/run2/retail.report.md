# Compiled policy: retail

- compiler model: `claude-haiku-5-5`
- policy sha: `2c9652afbce57d6e`
- rules: 70 | conditions: 90 {'data': 35, 'conversation': 43, 'llm': 12}
- verified checks: 75 | unverified (not enforced): 3
- compile cost: $0.145 in 168.6 s
- auth tools: {'find_user_id_by_email': 'result', 'find_user_id_by_name_zip': 'result'}

## Risk tiers

| tool | changes state | reversible | money | tier |
|---|---|---|---|---|
| calculate | False | True | False | low |
| cancel_pending_order | True | False | True | high |
| exchange_delivered_order_items | True | False | True | high |
| find_user_id_by_name_zip | False | True | False | low |
| find_user_id_by_email | False | True | False | low |
| get_order_details | False | True | False | low |
| get_product_details | False | True | False | low |
| get_item_details | False | True | False | low |
| get_user_details | False | True | False | low |
| list_all_product_types | False | True | False | low |
| modify_pending_order_address | True | True | False | medium |
| modify_pending_order_items | True | False | True | high |
| modify_pending_order_payment | True | True | True | high |
| modify_user_address | True | True | False | medium |
| return_delivered_order_items | True | False | True | high |
| transfer_to_human_agents | True | False | False | high |

## Rules

### calculate - calculate_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If the user is not yet authenticated, first ask for their email or their name and zip code and locate their user id before calculating.

### calculate - calculate_single_user_scope (all)
- [conversation, verified] The calculation must relate to the authenticated user's own request. If it relates to another user's task, deny that request instead of calculating.

### cancel_pending_order - cancel_pending_order_authenticated_user (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email or name + zip code. If not, authenticate the user before cancelling.

### cancel_pending_order - cancel_pending_order_own_order_only (all)
- [data, verified] The order's user id must match the authenticated user id (checked via get_order_details). If not, deny the request.

### cancel_pending_order - cancel_pending_order_status_pending (all)
- [data, verified] The order status must be 'pending' (checked via get_order_details) before cancelling. Otherwise deny the cancellation.

### cancel_pending_order - cancel_pending_order_order_id_grounded (all)
- [conversation, verified] The order id must be stated by the user or come from an order record the user confirmed; do not invent it.

### cancel_pending_order - cancel_pending_order_reason_valid (any)
- [data, verified] The reason argument is 'no longer needed'.
- [data, verified] The reason argument is 'ordered by mistake'.

### cancel_pending_order - cancel_pending_order_explicit_confirmation (all)
- [conversation, verified] The user must reply 'yes' to the agent's description of the cancellation (order id and reason) before the cancellation is executed. Otherwise ask for confirmation.

### exchange_delivered_order_items - exchange_delivered_order_items_authentication (all)
- [conversation, verified] ctx.verified_user_id must be set. If not, authenticate the user first by email or by name + zip code.

### exchange_delivered_order_items - exchange_delivered_order_items_own_order_only (all)
- [data, verified] The user id on the order (from get_order_details) must equal ctx.verified_user_id. Otherwise deny the request.

### exchange_delivered_order_items - exchange_delivered_order_items_order_delivered (all)
- [data, verified] The order status must be 'delivered' (checked via get_order_details) before exchanging.

### exchange_delivered_order_items - exchange_delivered_order_items_once_per_order (all)
- [data, verified] This order must not already have had an exchange executed in this conversation (ctx.times_executed of this tool for the order_id must be 0).

### exchange_delivered_order_items - exchange_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] The latest user message must be an explicit 'yes' to the exchange details the agent just listed.
- [conversation, verified] The agent message the user said yes to must mention the order_id.

### exchange_delivered_order_items - exchange_delivered_order_items_items_in_order (all)
- [data, verified] Each item_id must appear in the order's items (from get_order_details).
- [llm, llm] Before calling, remind the user to confirm they have provided all items they want to exchange, and collect all of them into item_ids.

### exchange_delivered_order_items - exchange_delivered_order_items_same_product_replacements (all)
- [data, verified] item_ids and new_item_ids must have the same length, and each new_item_id must be at the same position as the item it replaces.
- [data, verified] Each new item id must belong to the same product as the item it replaces (checked via get_item_details / get_product_details). Product type changes are not allowed.
- [data, verified] Each new item must be available (checked via get_item_details), and must be a different option than the original item.

### exchange_delivered_order_items - exchange_delivered_order_items_payment_method_valid (all)
- [conversation, verified] The payment_method_id must be one the user provided or chose (ctx.user_mentioned must hold for it). Do not invent it.
- [data, verified] The payment_method_id must be a payment method in the authenticated user's profile or the order's payment methods.
- [data, verified] If the payment method is a gift card, its balance must cover the price difference.

### find_user_id_by_name_zip - find_user_id_by_name_zip_email_first (any)
- [conversation, unverified] Either find_user_id_by_email has already been executed without finding the user, or the user says they cannot remember their email. Otherwise, ask for the email and look it up first.

### find_user_id_by_name_zip - find_user_id_by_name_zip_authentication_required (all)
- [conversation, verified] The user must not already be authenticated as a different user in this conversation. This lookup is only for the user's own identity.

### find_user_id_by_name_zip - find_user_id_by_name_zip_inputs_grounded_in_user_message (all)
- [conversation, verified] Ask the user for their first name, last name, and zip code if they have not provided them. Do not guess or make up any of these values.

### find_user_id_by_name_zip - find_user_id_by_name_zip_one_user_per_conversation (all)
- [conversation, verified] If a user has already been verified in this conversation, the name and zip must belong to that same user. Otherwise deny the request to help a different user.

### find_user_id_by_name_zip - find_user_id_by_name_zip_single_tool_call (all)
- [llm, llm] Do not issue this lookup together with another tool call or with a message to the user in the same turn.

### find_user_id_by_email - find_user_id_by_email_email_must_be_user_provided (all)
- [conversation, verified] The email must be grounded in what the user said (ctx.user_mentioned(email)). Ask the user for their email if they have not provided it.

### find_user_id_by_email - find_user_id_by_email_single_user_per_conversation (all)
- [conversation, unverified] Looking up a user id is only allowed if no user has been verified yet (ctx.verified_user_id is None) or the email belongs to the already verified user. Otherwise deny the request.

### get_order_details - get_order_details_rule_authenticated_user (all)
- [conversation, verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user first.

### get_order_details - get_order_details_rule_own_orders_only (all)
- [data, verified] The order's user id must equal the verified user id. Requests for orders of any other user must be denied.

### get_order_details - get_order_details_rule_order_id_grounded (any)
- [conversation, verified] The order id was provided by the user (ctx.user_mentioned(order_id) must hold).
- [data, verified] The order id must appear in the verified user's order list (fetched via get_user_details) so the agent can help the user look up their order id.

### get_order_details - get_order_details_rule_single_tool_call (all)
- [llm, llm] Make at most one tool call at a time, and do not respond to the user in the same turn as a tool call.

### get_product_details - get_product_details_user_authenticated (all)
- [conversation, verified] The user must be authenticated first (ctx.verified_user_id must be set). If not, ask for the email, or the name and zip code, to locate the user id before looking up product details.

### get_product_details - get_product_details_product_grounded (all)
- [conversation, verified] The product_id must be grounded in what the user provided or in a record looked up in this conversation (e.g. an order's details). Do not invent a product id; ask the user for the product if it is unknown.

### get_item_details - get_item_details_rule_authentication (all)
- [conversation, verified] The user must be authenticated first. If ctx.verified_user_id is not set, authenticate the user by email or by name plus zip code before looking up any item.

### get_item_details - get_item_details_rule_single_user_scope (all)
- [llm, llm] The item lookup must relate to the authenticated user's own orders, profile, or product information. If the request concerns another user, deny it.

### get_item_details - get_item_details_rule_item_id_not_invented (all)
- [llm, llm] The item_id must be provided by the user or taken from order or product records returned by tools. Do not make up item ids, and do not confuse item ids with product ids.

### get_item_details - get_item_details_rule_single_tool_call (all)
- [llm, llm] Make at most one tool call at a time, and do not respond to the user in the same turn as a tool call.

### get_user_details - get_user_details_authentication (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email, or via name and zip code. Ask for the email or the name and zip code if this has not been done.

### get_user_details - get_user_details_own_record_only (all)
- [conversation, verified] The user_id passed must equal the authenticated user's id. Requests about any other user must be denied.

### list_all_product_types - list_all_product_types_user_authenticated (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email, or via name + zip code (ctx.verified_user_id must be set). If not, authenticate the user before listing product types.

### modify_pending_order_address - modify_pending_order_address_rule_authenticated (all)
- [conversation, verified] The user identity must be authenticated (ctx.verified_user_id must be set) by locating the user id via email or via name + zip code before calling this tool. If not authenticated, ask the user to authenticate first.

### modify_pending_order_address - modify_pending_order_address_rule_own_order_only (all)
- [data, verified] The user_id on the order (from get_order_details) must equal the verified user id. If it does not, deny the request because it relates to another user.

### modify_pending_order_address - modify_pending_order_address_rule_status_pending (all)
- [data, verified] The order status must be 'pending' (checked with get_order_details). If it is not pending, the address cannot be modified.

### modify_pending_order_address - modify_pending_order_address_rule_explicit_confirmation (all)
- [conversation, verified] The agent must list the order id and the new address details and receive an explicit 'yes' from the user. The confirmation must mention the order id and the new address.

### modify_pending_order_address - modify_pending_order_address_rule_address_from_user (all)
- [conversation, verified] The address1, city, state, country and zip values must be provided by the user or taken from tool outputs. Do not make up any address information.

### modify_pending_order_items - modify_pending_order_items_authenticated_user (all)
- [conversation, verified] The user must be authenticated first (ctx.verified_user_id must be set). If not, authenticate the user by email or by name plus zip code.

### modify_pending_order_items - modify_pending_order_items_own_order_only (all)
- [data, verified] The order's user id must equal the verified user id (checked from get_order_details).

### modify_pending_order_items - modify_pending_order_items_status_pending (all)
- [data, verified] The order status must be 'pending' (checked from get_order_details). Otherwise deny the request.

### modify_pending_order_items - modify_pending_order_items_called_once (all)
- [data, verified] The order must not already have had its items modified in this conversation or be in status 'pending (items modifed)'.

### modify_pending_order_items - modify_pending_order_items_explicit_confirmation (all)
- [conversation, verified] The user must have explicitly said yes to the agent's message listing the order id and the item changes.

### modify_pending_order_items - modify_pending_order_items_items_complete (all)
- [llm, llm] Remind the user to confirm they have provided all items they want to modify before proceeding, and include every requested item in item_ids.

### modify_pending_order_items - modify_pending_order_items_new_items_valid (all)
- [data, verified] Each new item id must be available (checked from get_item_details or get_product_details).
- [data, verified] Each new item id must belong to the same product as the item it replaces, at the same list position.
- [data, verified] Each new item must have different product options from the original item.

### modify_pending_order_items - modify_pending_order_items_payment_method_valid (all)
- [conversation, verified] The user must have provided the payment method to pay or receive the price difference.
- [data, verified] The payment method id must exist in the user's profile (checked from get_user_details).
- [data, verified] If the payment method is a gift card, its balance must cover the price difference.

### modify_pending_order_payment - modify_pending_order_payment_authenticated (all)
- [conversation, verified] The user must be authenticated by email or by name and zip code before this action. If not, authenticate the user first.

### modify_pending_order_payment - modify_pending_order_payment_own_order_only (all)
- [data, verified] The order's user id must match the verified user id. If it does not, deny the request.

### modify_pending_order_payment - modify_pending_order_payment_status_pending (all)
- [data, verified] The order status must be 'pending', checked with get_order_details before the action. If it is not pending, deny the modification.

### modify_pending_order_payment - modify_pending_order_payment_explicit_confirmation (all)
- [conversation, verified] The user must reply with an explicit 'yes' to the agent's description of the payment modification. Otherwise, ask for confirmation.
- [conversation, verified] The confirmed agent message must list the order id and the new payment method id.

### modify_pending_order_payment - modify_pending_order_payment_method_rules (all)
- [data, verified] The payment_method_id must differ from the order's original payment method. If it is the same, tell the user this change is not allowed.
- [llm, llm] Only one payment method may be chosen for the order. Do not split the payment across several methods.
- [data, verified] The payment_method_id must be one of the payment methods on the user's profile, and the user must have provided it or chosen it from the listed options.

### modify_pending_order_payment - modify_pending_order_payment_gift_card_balance (any)
- [data, verified] The new payment method is not a gift card.
- [data, unverified] If the new payment method is a gift card, its balance must be at least the order total. If not, ask the user to choose another method.

### modify_user_address - modify_user_address_authenticated_user (all)
- [conversation, verified] The user must be authenticated first. If not, ask for email, or first name, last name and zip code, and locate the user id before proceeding.

### modify_user_address - modify_user_address_own_record_only (all)
- [conversation, verified] The user_id argument must equal the authenticated user id. If the request concerns another user, deny it.

### modify_user_address - modify_user_address_explicit_confirmation (all)
- [llm, llm] Before calling the tool, list the new default address details and ask the user for confirmation.
- [conversation, verified] The user must reply with an explicit 'yes' to the address change the agent described.
- [conversation, verified] The 'yes' must be to a message that lists the new address1, city, state and zip values being used.

### modify_user_address - modify_user_address_values_grounded (all)
- [conversation, verified] The address1, city, state and zip values must be provided by the user or otherwise grounded in the conversation. Do not make up address information.

### return_delivered_order_items - return_delivered_order_items_user_authenticated (all)
- [conversation, verified] The user must be authenticated first. Ask for email, or first name, last name and zip code, and locate the user id before proceeding.

### return_delivered_order_items - return_delivered_order_items_own_order_only (all)
- [data, verified] The order's user id must equal the verified user id (checked via get_order_details). If not, deny the request.

### return_delivered_order_items - return_delivered_order_items_status_delivered (all)
- [data, verified] The order status must be 'delivered' (checked via get_order_details). Otherwise the return cannot be made.

### return_delivered_order_items - return_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] List the return details (order id, items to be returned, refund payment method) and obtain an explicit 'yes' from the user before calling the tool.

### return_delivered_order_items - return_delivered_order_items_order_and_items_confirmed (all)
- [conversation, verified] The user must confirm the order id and the list of items to be returned before the return is made.

### return_delivered_order_items - return_delivered_order_items_refund_payment_method_allowed (any)
- [data, verified] The payment_method_id is the original payment method used for the order (checked via get_order_details).
- [data, verified] The payment_method_id is an existing gift card in the user's profile (checked via get_user_details).

### return_delivered_order_items - return_delivered_order_items_payment_method_provided_by_user (all)
- [conversation, verified] Ask the user for the payment method to receive the refund and use only the one the user provides or confirms.

### transfer_to_human_agents - transfer_to_human_agents_user_authenticated (all)
- [conversation, verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before any transfer.

### transfer_to_human_agents - transfer_to_human_agents_reason_valid (any)
- [conversation, verified] The user has explicitly asked to be transferred to a human agent.
- [llm, llm] The user's request cannot be handled with the available tools and policy actions (cancel, modify, return, exchange, address change, or information lookup for the user's own profile, orders, and products).

### transfer_to_human_agents - transfer_to_human_agents_own_records_only (all)
- [llm, llm] The issue must relate only to the authenticated user's own profile, orders, and addresses. Requests related to any other user must be denied, not transferred.

### transfer_to_human_agents - transfer_to_human_agents_not_against_policy (all)
- [llm, llm] The request must not be against this policy. If it is, deny it instead of transferring.
