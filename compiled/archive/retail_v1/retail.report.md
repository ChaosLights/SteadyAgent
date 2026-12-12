# Compiled policy: retail

- compiler model: `claude-haiku-5-5`
- policy sha: `2c9652afbce57d6e`
- rules: 65 | conditions: 80 {'data': 31, 'conversation': 33, 'llm': 16}
- verified checks: 62 | unverified (not enforced): 2
- compile cost: $0.124 in 157.3 s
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
| modify_pending_order_address | True | False | False | high |
| modify_pending_order_items | True | False | True | high |
| modify_pending_order_payment | True | False | True | high |
| modify_user_address | True | True | False | medium |
| return_delivered_order_items | True | False | True | high |
| transfer_to_human_agents | True | False | False | high |

## Rules

### calculate - calculate_rule_authentication (all)
- [conversation, verified] The user must be authenticated first: ctx.verified_user_id must be set by locating their user id via email or via name + zip code before calling calculate.

### calculate - calculate_rule_single_user_scope (all)
- [llm, llm] The calculation must relate to the authenticated user's own request; if it is part of a task for a different user, deny that request instead of calculating.

### cancel_pending_order - cancel_pending_order_authenticated_user (all)
- [conversation, verified] The user must have been authenticated by email or by name plus zip code, so ctx.verified_user_id must be set. If not, authenticate the user first.

### cancel_pending_order - cancel_pending_order_own_order_only (all)
- [data, verified] The order's user id must equal ctx.verified_user_id, as checked via get_order_details or get_user_details. If it belongs to another user, deny the request.

### cancel_pending_order - cancel_pending_order_status_pending (all)
- [data, verified] The order status must be 'pending' (checked via get_order_details before cancelling). Otherwise the order cannot be cancelled.

### cancel_pending_order - cancel_pending_order_valid_reason (all)
- [data, verified] The reason argument must be exactly 'no longer needed' or 'ordered by mistake'. Other reasons are not acceptable.

### cancel_pending_order - cancel_pending_order_details_listed (all)
- [llm, llm] Before asking for confirmation, the agent must list the action details (order id, reason, refund method) to the user.

### cancel_pending_order - cancel_pending_order_explicit_confirmation (all)
- [conversation, verified] The latest user message must be an explicit 'yes' to the cancellation the agent described. If not, ask for explicit confirmation.

### cancel_pending_order - cancel_pending_order_confirmed_order_and_reason (all)
- [conversation, verified] The user's 'yes' must be to a message that mentions the order id and the cancellation reason (ctx.confirmation_mentions(order_id, reason)).

### exchange_delivered_order_items - exchange_delivered_order_items_authenticated_user (all)
- [conversation, verified] The user must first be authenticated (ctx.verified_user_id must be set) by locating their user id via email or name + zip code. If not, authenticate the user first.

### exchange_delivered_order_items - exchange_delivered_order_items_own_order_only (all)
- [data, verified] The order's user id must equal the verified user id (checked via get_order_details). If not, deny the request.

### exchange_delivered_order_items - exchange_delivered_order_items_status_delivered (all)
- [data, verified] The order status must be 'delivered' (checked via get_order_details). Otherwise the exchange cannot be done.

### exchange_delivered_order_items - exchange_delivered_order_items_once_per_order (all)
- [conversation, verified] No prior successful exchange_delivered_order_items call may exist for this order (ctx.times_executed for this order_id must be 0).

### exchange_delivered_order_items - exchange_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to the exchange details the agent just listed, and those details must mention the order id.

### exchange_delivered_order_items - exchange_delivered_order_items_all_items_collected (all)
- [llm, llm] Remind the customer to confirm they have provided all items they want to exchange, and make sure the full list is collected before calling the tool.

### exchange_delivered_order_items - exchange_delivered_order_items_items_in_order (all)
- [data, verified] Each id in item_ids must appear in the order's items (checked via get_order_details).

### exchange_delivered_order_items - exchange_delivered_order_items_new_items_valid (all)
- [data, verified] Each new_item_id must be available (checked via get_item_details).
- [data, unverified] Each new_item_id must belong to the same product as the item it replaces at the same list position; product type changes are not allowed (checked via get_item_details and get_product_details).

### exchange_delivered_order_items - exchange_delivered_order_items_payment_method_valid (all)
- [data, verified] The payment_method_id must be provided by the user and must belong to the user's profile or order payment methods (checked via get_user_details or get_order_details).
- [data, verified] If the payment method is a gift card, its balance must cover the price difference.

### exchange_delivered_order_items - exchange_delivered_order_items_list_lengths_match (all)
- [data, verified] item_ids and new_item_ids must have the same length, with each new item id at the same position matching the item id.

### find_user_id_by_name_zip - find_user_id_by_name_zip_email_lookup_first (any)
- [data, verified] find_user_id_by_email must already have been called and returned a not-found error for this user. If it has not, call find_user_id_by_email first.
- [conversation, verified] The user must state that they cannot remember their email address. If they can provide it, use find_user_id_by_email instead.

### find_user_id_by_name_zip - find_user_id_by_name_zip_user_provided_details (all)
- [conversation, verified] Ask the user for their first name, last name, and zip code if any of them has not been provided. Do not make them up.

### find_user_id_by_name_zip - find_user_id_by_name_zip_single_user_only (all)
- [llm, llm] If a user is already verified, the name and zip provided must belong to that same user. Otherwise, deny the request to serve a different user.

### find_user_id_by_email - find_user_id_by_email_authenticate_with_user_email (all)
- [conversation, verified] The email argument must be an email the user actually provided in the conversation (check with ctx.user_mentioned). Do not make up or assume an email.
- [conversation, verified] Only one user may be helped per conversation. If a user is already verified, this lookup must not be used to switch to a different user.
- [llm, llm] The email must belong to the user who is making the request in this conversation. If the request concerns another person's account, deny it.
- [llm, llm] Make only one tool call at a time and do not send a message to the user in the same turn as a tool call.

### get_order_details - get_order_details_user_authenticated (all)
- [conversation, verified] The user must be authenticated first, by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before looking up the order.

### get_order_details - get_order_details_order_belongs_to_verified_user (all)
- [data, verified] The order's user id must equal the authenticated user's id (ctx.verified_user_id), as checked from the order record. If it belongs to another user, deny the request.

### get_product_details - get_product_details_user_authenticated (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email, or via name + zip code. Ask for the email, or the name and zip code, before looking up product details.

### get_product_details - get_product_details_product_id_not_item_id (all)
- [llm, llm] Use the product id (for example '6086499569') as product_id. Do not pass a variant item id, because product ids and item ids have no relation.

### get_item_details - get_item_details_rule_authenticated_user (all)
- [conversation, verified] The user must be authenticated first by locating their user id via email, or via name plus zip code (ctx.verified_user_id must be set). If not, ask for the email, or the name and zip code, and authenticate before looking up the item.

### get_user_details - get_user_details_authentication_required (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email or via name + zip code. If not yet authenticated, ask for email or name + zip code and locate the user id first.

### get_user_details - get_user_details_own_record_only (all)
- [conversation, verified] The user_id argument must equal the authenticated user's verified user id. Requests about any other user must be denied.
- [llm, llm] The user's request must be for information about their own profile or orders. Otherwise, deny it or transfer if out of scope.

### list_all_product_types - list_all_product_types_requires_authentication (all)
- [conversation, verified] The user must be authenticated first by locating their user id via email or via name + zip code (ctx.verified_user_id must be set). If not authenticated, authenticate the user before listing product types.

### list_all_product_types - list_all_product_types_within_user_scope (all)
- [llm, llm] The request must be for information about products related to the authenticated user's needs. Requests for tasks outside the policy scope must be denied or transferred.

### modify_pending_order_address - modify_pending_order_address_authenticated_user (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id must be set) before this tool is called. If not, authenticate the user first by email or by name plus zip code.

### modify_pending_order_address - modify_pending_order_address_own_order_only (all)
- [data, verified] The order's user id must match the verified user id (checked via get_order_details). If not, deny the request.

### modify_pending_order_address - modify_pending_order_address_status_pending (all)
- [data, verified] The order status must be 'pending' (checked via get_order_details). If it is not pending, deny the address change.

### modify_pending_order_address - modify_pending_order_address_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to the address change described by the agent, and that message must mention the order id.
- [llm, llm] Before asking for confirmation, the agent must explain the new shipping address and the order it applies to.

### modify_pending_order_address - modify_pending_order_address_no_invented_address (all)
- [conversation, verified] The address1, city, state, country, and zip values must be provided or confirmed by the user. Do not make up any address information.

### modify_pending_order_items - modify_pending_order_items_authentication (all)
- [conversation, verified] The user must be authenticated by user id lookup via email or name plus zip code before modifying items. If not, authenticate the user first.

### modify_pending_order_items - modify_pending_order_items_own_order_only (all)
- [data, verified] The order's user id must equal the authenticated user id. Deny the request if the order belongs to another user.

### modify_pending_order_items - modify_pending_order_items_status_pending (all)
- [data, verified] The order status must be 'pending' (check it with get_order_details before acting).

### modify_pending_order_items - modify_pending_order_items_only_once (all)
- [data, verified] This order must not already have had its items modified with modify_pending_order_items. If it has, the action cannot be taken again.

### modify_pending_order_items - modify_pending_order_items_same_product_available_items (all)
- [data, verified] Each new item id must be of the same product type as the item it replaces, at the same list position, and must have a different option. Product type changes are not allowed.
- [data, verified] Each new item must be available in inventory (check with get_item_details).

### modify_pending_order_items - modify_pending_order_items_payment_for_difference (all)
- [conversation, verified] The user must provide a payment method to pay or receive the refund of the price difference. Ask for it if missing.
- [data, unverified] If the chosen payment method is a gift card, its balance must cover the price difference.

### modify_pending_order_items - modify_pending_order_items_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to the listed modification details, and those details must mention the order id.

### modify_pending_order_items - modify_pending_order_items_complete_item_list (all)
- [llm, llm] Before calling the tool, collect all items the user wants to modify into one list and remind the user to confirm they have provided every item they want changed, since this action can only be done once.

### modify_pending_order_payment - modify_pending_order_payment_rule_authenticated (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email, or via name + zip code. If not, authenticate the user first.

### modify_pending_order_payment - modify_pending_order_payment_rule_own_order_only (all)
- [data, verified] The order's user id must equal the authenticated user id (checked from get_order_details against ctx.verified_user_id). If not, deny the request.

### modify_pending_order_payment - modify_pending_order_payment_rule_status_pending (all)
- [data, verified] The order status must be 'pending' (checked from get_order_details). If not, deny the modification.

### modify_pending_order_payment - modify_pending_order_payment_rule_explicit_confirmation (all)
- [conversation, verified] The user must explicitly answer 'yes' to the modification details the agent described (order id and new payment method). Ask for explicit confirmation first.

### modify_pending_order_payment - modify_pending_order_payment_rule_different_single_payment (all)
- [data, verified] The payment_method_id must differ from the order's original payment method (checked from get_order_details). If it is the same, ask the user for a different payment method.

### modify_pending_order_payment - modify_pending_order_payment_rule_gift_card_balance (any)
- [data, verified] The new payment method is not a gift card (payment_method_id does not refer to a gift card).
- [data, verified] The gift card's balance (checked from get_user_details) must be at least the order total (checked from get_order_details). If not, ask the user for a different payment method.

### modify_user_address - modify_user_address_authentication (all)
- [conversation, verified] The user must be authenticated by email or by name plus zip code first (ctx.verified_user_id must be set). Even if the user gives a user id, authenticate first.

### modify_user_address - modify_user_address_own_user_only (all)
- [data, verified] The user_id argument must equal the verified user id (ctx.verified_user_id). If the request concerns another user, deny it.

### modify_user_address - modify_user_address_default_address_scope (all)
- [llm, llm] The user must be asking to modify their default user address. Requests for other tasks or other users' addresses must be denied.

### modify_user_address - modify_user_address_details_listed_and_confirmed (all)
- [llm, llm] Before asking for confirmation, the agent must list the full new address details (address1, address2, city, state, country, zip) to the user.
- [conversation, verified] The user's latest message must be an explicit yes to the address change the agent just described.
- [conversation, verified] The yes confirmation must refer to the new address values (address1, city, state, zip) that the agent listed.

### modify_user_address - modify_user_address_values_from_user (all)
- [conversation, verified] The new address line, city, state and zip used in the call must have been provided by the user (ctx.user_mentioned). Do not make up address information; ask the user for missing details.

### return_delivered_order_items - return_delivered_order_items_authenticated (all)
- [conversation, verified] The user identity must be authenticated via find_user_id_by_email or find_user_id_by_name_zip before returning items (ctx.verified_user_id must be set).

### return_delivered_order_items - return_delivered_order_items_own_order (all)
- [data, verified] The order's user id must equal the verified user id (checked from get_order_details against ctx.verified_user_id). Otherwise deny the request.

### return_delivered_order_items - return_delivered_order_items_status_delivered (all)
- [data, verified] The order status must be 'delivered' (it is checked from get_order_details). If it is not, the return cannot be made.

### return_delivered_order_items - return_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] The agent must list the return details (order id and items) and the user must answer 'yes' to that exact action (ctx.confirmation_mentions must cover the order id and item ids).

### return_delivered_order_items - return_delivered_order_items_payment_provided (all)
- [conversation, verified] The user must have provided the payment method id that will receive the refund; ask the user for it if not provided.

### return_delivered_order_items - return_delivered_order_items_refund_destination (any)
- [data, verified] The payment_method_id must equal the original payment method of the order (checked from get_order_details).
- [data, verified] The payment_method_id must be an existing gift card in the user's profile (checked from get_user_details).

### transfer_to_human_agents - transfer_to_human_agents_authenticated_first (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id is not None) before the transfer. If not, authenticate by email or name plus zip code first.

### transfer_to_human_agents - transfer_to_human_agents_only_when_requested_or_out_of_scope (any)
- [llm, llm] The user has explicitly asked for a human agent in the conversation.
- [llm, llm] The user's request cannot be solved with the available tools and the policy's scope of actions (cancel/modify/return/exchange pending or delivered orders, modify default address, provide information about own profile, orders and products).

### transfer_to_human_agents - transfer_to_human_agents_not_a_policy_violation (all)
- [llm, llm] The request must not be against the policy (for example a request about another user's records or a disallowed cancellation reason). Such requests must be denied rather than transferred.
