# Compiled policy: retail

- compiler model: `claude-haiku-5-5`
- policy sha: `2c9652afbce57d6e`
- rules: 74 | conditions: 84 {'data': 38, 'conversation': 34, 'llm': 12}
- verified checks: 71 | unverified (not enforced): 1
- compile cost: $0.137 in 173.5 s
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

### calculate - calculate_rule_authentication (all)
- [conversation, verified] The user identity must be authenticated first (ctx.verified_user_id must be set) by locating the user id via email or via name + zip code. If not authenticated, ask for email, or first name, last name and zip code, and locate the user id before calculating.

### calculate - calculate_rule_single_user_scope (all)
- [llm, llm] The calculation must be part of a request related to the authenticated user only. Deny calculations tied to any other user's tasks or records.

### cancel_pending_order - cancel_pending_order_authenticated_user (all)
- [conversation, verified] The user must be authenticated first. If not, authenticate by locating the user id via email, or via name + zip code, before cancelling.

### cancel_pending_order - cancel_pending_order_own_order_only (all)
- [data, verified] The order's user id must match the authenticated user id (checked via get_order_details). If it does not, deny the request.

### cancel_pending_order - cancel_pending_order_status_pending (all)
- [data, verified] The order status must be 'pending' (check it with get_order_details). If it is 'processed', 'delivered', or 'cancelled', the order cannot be cancelled.

### cancel_pending_order - cancel_pending_order_reason_valid (all)
- [data, verified] The reason argument must be exactly 'no longer needed' or 'ordered by mistake'. Other reasons are not acceptable and must be refused.

### cancel_pending_order - cancel_pending_order_user_confirms_order_and_reason (all)
- [conversation, verified] The agent must have listed the order id and reason, and the user must have said yes to that message, so that the confirmation mentions both the order id and the reason.

### cancel_pending_order - cancel_pending_order_explicit_yes_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to the cancellation details the agent listed. List the cancellation details and ask for explicit confirmation first.

### exchange_delivered_order_items - exchange_delivered_order_items_authenticated_user (all)
- [conversation, verified] The user identity must be authenticated (ctx.verified_user_id is set) by locating the user id via email or name plus zip code before exchanging items.

### exchange_delivered_order_items - exchange_delivered_order_items_own_order_only (all)
- [data, verified] The order's user id must equal the verified user id (checked via get_order_details or get_user_details). Otherwise deny the request.

### exchange_delivered_order_items - exchange_delivered_order_items_order_status_delivered (all)
- [data, verified] The order status must be 'delivered' (checked via get_order_details). If it is not, the exchange cannot be done.

### exchange_delivered_order_items - exchange_delivered_order_items_once_per_order (all)
- [data, verified] The exchange tool must not have already been executed successfully for this order_id (ctx.times_executed is 0).

### exchange_delivered_order_items - exchange_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply yes to an agent message that lists the exchange details and mentions the order id.

### exchange_delivered_order_items - exchange_delivered_order_items_items_collected (all)
- [llm, llm] Remind the user to confirm they have provided all items they want to exchange, and include the full list in the call.

### exchange_delivered_order_items - exchange_delivered_order_items_item_lists_valid (all)
- [data, verified] Every id in item_ids must be an item in the order (checked via get_order_details).
- [data, verified] Each new_item_ids entry must be available and belong to the same product as the item at the same position in item_ids (checked via get_item_details and get_product_details), and must differ in option.
- [data, verified] item_ids and new_item_ids must have the same length so that they pair position by position.

### exchange_delivered_order_items - exchange_delivered_order_items_payment_method_valid (all)
- [conversation, verified] The user must have chosen the payment method for the price difference.
- [data, verified] The payment_method_id must be one of the verified user's payment methods (checked via get_user_details).

### exchange_delivered_order_items - exchange_delivered_order_items_gift_card_balance (any)
- [data, verified] The chosen payment method is not a gift card.
- [data, verified] The gift card balance must be at least the price difference (checked via get_user_details and calculate).

### find_user_id_by_name_zip - find_user_id_by_name_zip_email_first (any)
- [data, verified] find_user_id_by_email must already have been executed in this conversation and returned that the user was not found (check ctx.executed_tools and the result of find_user_id_by_email).
- [conversation, verified] The user must state that they cannot remember their email address before name and zip lookup is used.

### find_user_id_by_name_zip - find_user_id_by_name_zip_values_from_user (all)
- [conversation, verified] Ask the user for their first name, last name and zip code if they have not provided them, and only use values the user mentioned.

### find_user_id_by_name_zip - find_user_id_by_name_zip_single_user_only (all)
- [conversation, verified] If a user is already authenticated (ctx.verified_user_id is set), do not look up another user; deny requests related to any other user.

### find_user_id_by_name_zip - find_user_id_by_name_zip_one_tool_call_at_a_time (all)
- [llm, llm] Do not send a message to the user in the same turn as this tool call, and do not make more than one tool call at a time.

### find_user_id_by_email - find_user_id_by_email_email_from_user (all)
- [conversation, verified] The email argument must have been mentioned by the user (ctx.user_mentioned on the email value). If not, ask the user for their email or for their name and zip code.

### find_user_id_by_email - find_user_id_by_email_single_user_only (any)
- [conversation, verified] No user has been authenticated yet (ctx.verified_user_id is None).
- [data, unverified] The user id returned for this email must equal ctx.verified_user_id; otherwise deny the request as it concerns another user.

### get_order_details - get_order_details_rule_authenticated_user (all)
- [conversation, verified] The user identity must be authenticated first (ctx.verified_user_id must be set). If not, ask for email, or name and zip code, and locate the user id before looking up the order.

### get_order_details - get_order_details_rule_own_order_only (all)
- [data, verified] The user id on the order (checked from get_order_details) must equal the authenticated user id. If it belongs to another user, deny the request.

### get_order_details - get_order_details_rule_one_tool_call_at_a_time (all)
- [llm, llm] Make only this single tool call in this turn; do not also write a message to the user in the same turn.

### get_product_details - get_product_details_user_authenticated (all)
- [conversation, verified] The user identity must be authenticated by email or by name plus zip code before any product lookup. If not authenticated, ask the user for their email or name and zip code first.

### get_product_details - get_product_details_within_scope (all)
- [llm, llm] The product being looked up must be related to the authenticated user's request for product information (for example a product in their orders or a product they asked about). Do not look up products for unrelated purposes or make up product ids.

### get_item_details - get_item_details_user_authenticated (all)
- [conversation, verified] The user identity must be authenticated first (ctx.verified_user_id must be set). If not, authenticate the user by email, or by name and zip code, before calling get_item_details.

### get_item_details - get_item_details_within_user_scope (all)
- [llm, llm] The item lookup must serve a product information request from the authenticated user, not a task for any other user. Deny requests related to other users.

### get_user_details - get_user_details_authenticated_user (all)
- [conversation, verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before calling get_user_details.

### get_user_details - get_user_details_own_record_only (all)
- [conversation, verified] The user_id argument must equal the authenticated user id (ctx.verified_user_id). Requests about any other user must be denied.

### get_user_details - get_user_details_within_scope (all)
- [llm, llm] The user's request must be for information about their own profile, orders, or related products. Requests outside this scope must be denied or transferred.

### list_all_product_types - list_all_product_types_user_authenticated (all)
- [conversation, verified] The user identity must be authenticated first by locating their user id via email, or via name + zip code. If not authenticated, ask for email or name and zip code and authenticate before calling this tool.

### list_all_product_types - list_all_product_types_within_scope (all)
- [llm, llm] The request must be for product information that helps the authenticated user; if it is unrelated to the agent's supported tasks, deny it or transfer to a human agent if it cannot be handled within scope.

### modify_pending_order_address - modify_pending_order_address_rule_authenticated (all)
- [conversation, verified] The user must be authenticated first (ctx.verified_user_id must be set) by locating their user id via email or via name + zip code. If not, authenticate the user before proceeding.

### modify_pending_order_address - modify_pending_order_address_rule_own_order (all)
- [data, verified] The order's user id must equal the verified user id (checked from get_order_details). If not, deny the request.

### modify_pending_order_address - modify_pending_order_address_rule_pending_status (all)
- [data, verified] The order status must be 'pending' (checked from get_order_details). If it is not, the address cannot be modified.

### modify_pending_order_address - modify_pending_order_address_rule_explicit_confirmation (all)
- [conversation, verified] The latest user message must be an explicit 'yes' to the address modification details described by the agent. Otherwise, list the details and ask for confirmation.

### modify_pending_order_address - modify_pending_order_address_rule_confirm_order_id (all)
- [conversation, verified] The agent's message that the user said 'yes' to must mention the order id being modified.

### modify_pending_order_address - modify_pending_order_address_rule_confirm_address (all)
- [conversation, verified] The agent's message that the user said 'yes' to must list the new address (address1, city, and zip) being applied.

### modify_pending_order_address - modify_pending_order_address_rule_address_from_user (all)
- [llm, llm] All address fields (address1, address2, city, state, country, zip) must be provided by the user in the conversation; do not make up any address information. Use an empty string for address2 if the user gives none.

### modify_pending_order_items - modify_pending_order_items_authenticated (all)
- [conversation, verified] The user must be authenticated by email or by name plus zip code before this tool is called. If not, authenticate the user first.

### modify_pending_order_items - modify_pending_order_items_order_owned_by_user (all)
- [data, verified] The order's user id must equal the authenticated user id (checked via get_order_details). If it does not, deny the request.

### modify_pending_order_items - modify_pending_order_items_order_pending (all)
- [data, verified] The order status must be 'pending' (checked via get_order_details) before modifying items.

### modify_pending_order_items - modify_pending_order_items_called_once (all)
- [data, verified] modify_pending_order_items must not have already been executed successfully for this order_id.

### modify_pending_order_items - modify_pending_order_items_explicit_confirmation (all)
- [conversation, verified] The user must reply with an explicit 'yes' to the agent's description of the item modification that mentions the order id.

### modify_pending_order_items - modify_pending_order_items_same_product_different_option (all)
- [data, verified] Each new_item_id must belong to the same product as the corresponding item_id (checked via get_item_details and get_product_details). If not, deny the change.
- [data, verified] Each new_item_id must have different product options from its corresponding item_id.

### modify_pending_order_items - modify_pending_order_items_new_items_available (all)
- [data, verified] Each new_item_id must have availability (checked via get_item_details). If not available, tell the user it cannot be selected.

### modify_pending_order_items - modify_pending_order_items_positional_lists (all)
- [data, verified] item_ids and new_item_ids must have the same length, and each new_item_id must match the item_id in the same position. item_ids must belong to the order.

### modify_pending_order_items - modify_pending_order_items_payment_method_valid (all)
- [data, verified] payment_method_id must be a payment method in the authenticated user's profile (checked via get_user_details).

### modify_pending_order_items - modify_pending_order_items_gift_card_balance (all)
- [data, verified] If the payment method is a gift card, its balance must be at least the price difference (checked via get_user_details).

### modify_pending_order_items - modify_pending_order_items_complete_list (all)
- [llm, llm] Before calling the tool, remind the user to confirm they have provided all items they want to modify, and collect all items into one list.

### modify_pending_order_payment - modify_pending_order_payment_authenticated_user (all)
- [conversation, verified] The user must be authenticated first. If not, locate the user id via email or via name and zip code before proceeding.

### modify_pending_order_payment - modify_pending_order_payment_own_order_only (all)
- [data, verified] The order's user id must equal the authenticated user id (check with get_order_details). If not, deny the request.

### modify_pending_order_payment - modify_pending_order_payment_status_pending (all)
- [data, verified] The order status must be 'pending' (check with get_order_details). If it is not, the payment cannot be modified.

### modify_pending_order_payment - modify_pending_order_payment_different_method (all)
- [data, verified] The payment_method_id must differ from the order's original payment method (check with get_order_details). If it is the same, ask the user to choose a different payment method.

### modify_pending_order_payment - modify_pending_order_payment_gift_card_balance (any)
- [data, verified] The new payment method is not a gift card (its id does not start with 'gift_card').
- [data, verified] If the new payment method is a gift card, its balance must be at least the order total (check with get_order_details or get_user_details). If not, tell the user the gift card balance is insufficient.

### modify_pending_order_payment - modify_pending_order_payment_explicit_confirmation (all)
- [conversation, verified] The user must explicitly confirm with 'yes' to the payment modification the agent just described, and that description must mention the order id. Otherwise ask for explicit confirmation.

### modify_pending_order_payment - modify_pending_order_payment_once_per_order (all)
- [data, verified] The modify_pending_order_payment tool must not have already been executed successfully for this order (check with the execution tracker). If it has, deny the request.

### modify_user_address - modify_user_address_authenticated_user (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email, or via name + zip code. If not authenticated, ask for email or name and zip code and look up the user id first.

### modify_user_address - modify_user_address_own_user_only (all)
- [data, verified] The user_id argument must equal the authenticated user id (ctx.verified_user_id). If it does not, deny the request because only one user can be helped per conversation.

### modify_user_address - modify_user_address_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to the address change the agent described immediately before.
- [conversation, verified] The address the user said yes to must be listed in the agent's message, including address1, city and zip.

### modify_user_address - modify_user_address_details_from_user (all)
- [llm, llm] All address fields (address1, address2, city, state, country, zip) must be provided by the user or come from tool outputs. Do not make up any information or procedures; ask the user for any missing field.

### return_delivered_order_items - return_delivered_order_items_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If it is not, authenticate the user first by email or by name plus zip code.

### return_delivered_order_items - return_delivered_order_items_own_order_only (all)
- [data, verified] The order's user id must equal the verified user id (checked from get_order_details). If not, deny the request.

### return_delivered_order_items - return_delivered_order_items_status_delivered (all)
- [data, verified] The order status must be 'delivered' (checked from get_order_details). Otherwise the return cannot be made.

### return_delivered_order_items - return_delivered_order_items_items_in_order (all)
- [data, verified] Each item id in item_ids must appear among the items of the order (checked from get_order_details).

### return_delivered_order_items - return_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] The agent must list the return details (order id and items) and obtain an explicit 'yes' from the user. The confirmation must mention the order id and the item ids.

### return_delivered_order_items - return_delivered_order_items_payment_method_provided (all)
- [conversation, verified] The user must choose the payment method that will receive the refund. Ask the user for it if they have not provided one.

### return_delivered_order_items - return_delivered_order_items_refund_destination (any)
- [data, verified] payment_method_id must equal the original payment method of the order (checked from get_order_details).
- [data, verified] payment_method_id must be an existing gift card in the user's profile (checked from get_user_details).

### transfer_to_human_agents - transfer_to_human_agents_rule_authentication (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email or via name + zip code. If not authenticated, authenticate the user before any transfer.

### transfer_to_human_agents - transfer_to_human_agents_rule_out_of_scope (all)
- [llm, llm] Confirm that the user's request cannot be handled with the agent's allowed actions and tools (cancel/modify pending orders, return/exchange delivered orders, modify default address, provide information about the user's profile, orders and products). If it can be handled within scope, handle it instead of transferring.

### transfer_to_human_agents - transfer_to_human_agents_rule_own_records_only (all)
- [conversation, verified] The request must not concern any other user. Requests for tasks related to another user must be denied, not transferred.
