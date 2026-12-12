# Compiled policy: retail

- compiler model: `claude-haiku-5-5`
- policy sha: `2c9652afbce57d6e`
- rules: 78 | conditions: 97 {'data': 30, 'conversation': 54, 'llm': 13}
- verified checks: 83 | unverified (not enforced): 1
- compile cost: $0.150 in 169.2 s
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
| modify_pending_order_payment | True | False | True | high |
| modify_user_address | True | True | False | medium |
| return_delivered_order_items | True | False | True | high |
| transfer_to_human_agents | True | False | False | high |

## Rules

### calculate - calculate_requires_authentication (all)
- [conversation, verified] The user identity must be verified (ctx.verified_user_id is set) before calling calculate. If it is not, authenticate the user by email or by name + zip code first.

### cancel_pending_order - cancel_pending_order_authenticated_user (all)
- [conversation, verified] ctx.verified_user_id must be set. If it is not, authenticate the user first by email or by name + zip code.

### cancel_pending_order - cancel_pending_order_own_order_only (all)
- [data, verified] The order's user id must equal ctx.verified_user_id (checked via get_order_details or get_user_details). If not, deny the request.

### cancel_pending_order - cancel_pending_order_status_must_be_pending (all)
- [data, verified] The order status must be 'pending' (checked via get_order_details). If it is 'processed', 'delivered', or 'cancelled', do not cancel.

### cancel_pending_order - cancel_pending_order_reason_allowed (any)
- [conversation, verified] The reason is 'no longer needed', as stated by the user.
- [conversation, verified] The reason is 'ordered by mistake', as stated by the user.

### cancel_pending_order - cancel_pending_order_order_id_grounded (all)
- [conversation, verified] The order id must be grounded in what the user provided or confirmed (ctx.user_mentioned(order_id)). Do not invent an order id.

### cancel_pending_order - cancel_pending_order_user_confirmed_order_id_and_reason (all)
- [conversation, verified] The user must have said 'yes' to an agent message that lists the order id (ctx.confirmation_mentions(order_id)). Otherwise, list the order id and reason and ask for confirmation.
- [conversation, verified] The agent message the user said 'yes' to must also state the cancellation reason (ctx.confirmation_mentions(reason)).

### cancel_pending_order - cancel_pending_order_explicit_yes_before_action (all)
- [conversation, verified] The latest user message must be an explicit 'yes' to the cancellation details the agent just described (ctx.user_confirmed). If not, list the details and ask for explicit confirmation first.

### exchange_delivered_order_items - exchange_delivered_order_items_authenticated (all)
- [conversation, verified] The user identity must be authenticated first by locating their user id via email or name + zip code. If not, authenticate the user before proceeding.

### exchange_delivered_order_items - exchange_delivered_order_items_own_order_only (all)
- [data, verified] The order must belong to the authenticated user id (checked via get_order_details against the verified user). Deny requests for other users' orders.

### exchange_delivered_order_items - exchange_delivered_order_items_order_status_delivered (all)
- [data, verified] The order status must be 'delivered' (check it with get_order_details before exchanging).

### exchange_delivered_order_items - exchange_delivered_order_items_once_per_order (all)
- [conversation, verified] This order must not already have had an exchange or modify-items action executed in this conversation.

### exchange_delivered_order_items - exchange_delivered_order_items_items_belong_to_order (all)
- [data, verified] Every id in item_ids must be among the items ordered in this order (check with get_order_details).

### exchange_delivered_order_items - exchange_delivered_order_items_new_items_valid (all)
- [data, verified] new_item_ids must have the same length as item_ids, with each new item matching the item at the same position and being the same product.
- [data, verified] Each new item must be available in inventory (check with get_item_details).
- [data, verified] No product type change is allowed; each new item must belong to the same product as the original item.

### exchange_delivered_order_items - exchange_delivered_order_items_payment_method_valid (all)
- [conversation, verified] The payment method id must be one the user provided or one from the user or order details; ask the user which payment method to use.
- [data, verified] If the payment method is a gift card, its balance must cover the price difference (check with get_user_details).

### exchange_delivered_order_items - exchange_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] The user must explicitly answer 'yes' to the exchange details the agent listed, including the order id.
- [conversation, verified] The order id must be confirmed by the user in the message they said yes to.

### exchange_delivered_order_items - exchange_delivered_order_items_all_items_collected (all)
- [llm, llm] Remind the customer to confirm they have provided all items they want to exchange before proceeding.

### find_user_id_by_name_zip - find_user_id_by_name_zip_email_first (any)
- [conversation, verified] find_user_id_by_email must already have been tried and returned that the user was not found. If not, ask for the email and call find_user_id_by_email first.
- [conversation, verified] The user must have said they cannot remember their email. If not, ask for the email address first.

### find_user_id_by_name_zip - find_user_id_by_name_zip_values_from_user (all)
- [conversation, verified] The first name, last name and zip code must be the values the user actually provided. Ask the user for any missing value.
- [conversation, verified] Only one user may be helped per conversation. If a different user is already verified, deny this request.

### find_user_id_by_name_zip - find_user_id_by_name_zip_same_requester (all)
- [llm, llm] The name and zip must be those of the person making the request. Do not look up another person's account to act on their behalf.

### find_user_id_by_name_zip - find_user_id_by_name_zip_one_tool_call_at_a_time (all)
- [llm, llm] Do not call this tool in the same turn as a message to the user, and do not make more than one tool call at a time.

### find_user_id_by_email - find_user_id_by_email_rule_authenticate_with_email (all)
- [conversation, verified] The email passed to the lookup must be the email the user provided in the conversation. If the user has not given an email, ask for it or use name plus zip code instead.

### find_user_id_by_email - find_user_id_by_email_rule_one_user_per_conversation (any)
- [conversation, verified] No user has been authenticated yet in this conversation (ctx.verified_user_id is None), so this lookup establishes the one user being served.
- [data, verified] The user id returned for this email must equal the already verified user id (ctx.verified_user_id). If it differs, deny the request because it concerns another user.

### find_user_id_by_email - find_user_id_by_email_rule_no_invented_information (all)
- [conversation, verified] The email must be grounded in what the user said. Do not invent or guess an email address.

### get_order_details - get_order_details_rule_authenticated (all)
- [conversation, verified] The user must first be authenticated by email, or by name and zip code, before any order lookup. If not, authenticate the user first (ctx.verified_user_id must be set).

### get_order_details - get_order_details_rule_own_order_only (all)
- [data, verified] The order's user id must match the authenticated user id. If the order belongs to another user, deny the request.

### get_product_details - get_product_details_user_authenticated (all)
- [conversation, verified] The user must first be authenticated by email, or by name plus zip code, before product details are retrieved (ctx.verified_user_id must be set). If not, authenticate the user first.

### get_product_details - get_product_details_product_id_grounded (all)
- [conversation, verified] The product_id must be grounded in the user's message or in a tool output seen in this conversation. Do not guess or make up a product id.

### get_item_details - get_item_details_user_authenticated (all)
- [conversation, verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before looking up the item.

### get_item_details - get_item_details_item_id_grounded (all)
- [conversation, verified] The item_id must be provided by the user or appear in order or user records retrieved in this conversation (checked with ctx.user_mentioned). Do not guess or make up an item id.

### get_item_details - get_item_details_only_authenticated_user_scope (all)
- [conversation, unverified] The lookup must relate to the authenticated user's own orders, profile, or related products. If the request concerns another user, deny it.

### get_item_details - get_item_details_item_id_not_product_id (all)
- [llm, llm] Confirm the value is an item id (variant item) and not a product id. If only a product id is known, use get_product_details or the order details to find the correct item id first.

### get_item_details - get_item_details_single_tool_call (all)
- [llm, llm] Make this call alone, without also responding to the user in the same turn.

### get_user_details - get_user_details_authenticated_first (all)
- [conversation, verified] The user must first be authenticated by email or by name + zip code (ctx.verified_user_id must be set). Ask for an email or name + zip code and authenticate before looking up any user details.

### get_user_details - get_user_details_own_record_only (all)
- [conversation, verified] The user_id argument must equal the authenticated user's id (ctx.verified_user_id). Deny any request to look up details of another user.

### get_user_details - get_user_details_in_scope_request (all)
- [llm, llm] The lookup must serve a request for information about the authenticated user's own profile or orders. Requests outside this scope must be denied or transferred.

### list_all_product_types - list_all_product_types_authenticated_user (all)
- [conversation, verified] The user identity must already be authenticated (ctx.verified_user_id is set). If it is not, authenticate the user by email or by name + zip code before listing product types.

### list_all_product_types - list_all_product_types_in_scope (all)
- [llm, llm] The user's request must be for information about related products (or orders/profile) that the agent is allowed to provide. If the request is for something outside this scope, deny it or transfer to a human agent if it cannot be handled.

### modify_pending_order_address - modify_pending_order_address_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If it is not, authenticate the user first by email or by name + zip code.

### modify_pending_order_address - modify_pending_order_address_own_order (all)
- [data, verified] The user_id on the order (from get_order_details) must equal ctx.verified_user_id. If it does not, deny the request.

### modify_pending_order_address - modify_pending_order_address_status_pending (all)
- [data, verified] The order status must be 'pending' (check it with get_order_details). If it is not, deny the address change.

### modify_pending_order_address - modify_pending_order_address_order_id_grounded (all)
- [conversation, verified] The order id passed to the tool must be grounded in what the user provided or in a record looked up in this conversation.

### modify_pending_order_address - modify_pending_order_address_new_address_grounded (all)
- [conversation, verified] address1, address2, city, state, country and zip must all be grounded in what the user said. Ask the user for any missing part of the address.

### modify_pending_order_address - modify_pending_order_address_explicit_confirmation (all)
- [conversation, verified] The user's latest message must be an explicit 'yes' to the action the agent just described, and that description must mention the order id and the new address. Otherwise ask for explicit confirmation.

### modify_pending_order_address - modify_pending_order_address_details_explained (all)
- [llm, llm] Before asking for confirmation, the agent must clearly list the order id and the full new shipping address (address1, address2, city, state, country, zip) to the user.

### modify_pending_order_items - modify_pending_order_items_rule_authenticated (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id set) via email or name+zip before any order modification. If not, authenticate first.

### modify_pending_order_items - modify_pending_order_items_rule_own_order_only (all)
- [data, verified] The order's user id (from get_order_details) must equal the authenticated user id. Otherwise deny the request.

### modify_pending_order_items - modify_pending_order_items_rule_status_pending (all)
- [data, verified] The order status must be 'pending' (check via get_order_details). Otherwise deny the modification.

### modify_pending_order_items - modify_pending_order_items_rule_once_only (all)
- [data, verified] modify_pending_order_items must not have already been executed successfully for this order (times_executed must be 0).

### modify_pending_order_items - modify_pending_order_items_rule_same_product_available (all)
- [data, verified] Each new item id must belong to the same product as the item it replaces (same position in the lists), and must have a different option. item_ids and new_item_ids must have equal length.
- [data, verified] Each new item must be available in inventory (check via get_item_details).

### modify_pending_order_items - modify_pending_order_items_rule_payment_method (all)
- [conversation, verified] The user must explicitly provide the payment method to pay or receive the refund of the price difference, and it must be one of the user's payment methods in their profile.
- [data, verified] If the payment method is a gift card, its balance must cover the price difference (check via get_user_details).

### modify_pending_order_items - modify_pending_order_items_rule_explicit_confirmation (all)
- [conversation, verified] The user must explicitly answer 'yes' to the agent's description of the order id and item changes listed right before the call.

### modify_pending_order_items - modify_pending_order_items_rule_items_grounded (all)
- [conversation, verified] The item ids to be modified and their replacement ids must be grounded in what the user provided or confirmed, not invented by the agent.

### modify_pending_order_items - modify_pending_order_items_rule_confirm_all_items (all)
- [llm, llm] Before calling the tool, remind the customer to confirm they have provided all the items they want to modify, since this action can only be done once.

### modify_pending_order_payment - modify_pending_order_payment_authenticated (all)
- [conversation, verified] The user must be authenticated via email or name + zip code first (ctx.verified_user_id must be set). If not, authenticate the user before doing anything else.

### modify_pending_order_payment - modify_pending_order_payment_own_order_only (all)
- [data, verified] The order's user id must match the verified user id (check with get_order_details). If not, deny the request.

### modify_pending_order_payment - modify_pending_order_payment_status_pending (all)
- [data, verified] The order status must be 'pending' (checked with get_order_details). If it is not pending, the payment method cannot be modified.

### modify_pending_order_payment - modify_pending_order_payment_explicit_confirmation (all)
- [conversation, verified] The user must explicitly say yes to the described payment modification, and that message must mention the order id.
- [conversation, verified] The agent message the user confirmed must list the order id and the new payment method details.

### modify_pending_order_payment - modify_pending_order_payment_single_different_method (all)
- [data, verified] The payment_method_id must differ from the order's original payment method (check with get_order_details). If it is the same, ask the user to choose a different method.

### modify_pending_order_payment - modify_pending_order_payment_method_belongs_to_user (all)
- [data, verified] The payment_method_id must be one of the payment methods on the user's profile (check with get_user_details). If not, ask the user to choose one that exists.

### modify_pending_order_payment - modify_pending_order_payment_gift_card_balance (any)
- [data, verified] The new payment method is not a gift card (payment_method_id does not start with 'gift_card').
- [data, verified] The gift card balance must be at least the order total (check with get_user_details and get_order_details). If not, the user must choose another payment method.

### modify_pending_order_payment - modify_pending_order_payment_method_grounded_in_user_input (all)
- [conversation, verified] The payment_method_id must be something the user mentioned or that appears in the user or order details. Do not invent payment method ids.

### modify_user_address - modify_user_address_authenticated_user (all)
- [conversation, verified] The user must first be authenticated by email, or by name and zip code, before changing the address. If not, authenticate the user first.

### modify_user_address - modify_user_address_own_account_only (all)
- [conversation, verified] The user_id argument must equal the authenticated user's id. Deny requests to change the address of any other user.
- [conversation, verified] The request must be to modify the user's default user address, which is within the agent's scope.

### modify_user_address - modify_user_address_explicit_confirmation (all)
- [conversation, verified] The user must explicitly confirm with 'yes' to the address change described by the agent right before the call.
- [conversation, verified] The confirmed agent message must list the full new address (address1, city, state, zip, country).

### modify_user_address - modify_user_address_values_grounded (all)
- [conversation, verified] The address1, city, state, zip and country values must be provided by the user. Do not invent or guess any of them.
- [llm, llm] The address2 value must be what the user provided, or empty if the user gave no second line. Do not invent it.

### return_delivered_order_items - return_delivered_order_items_user_authenticated (all)
- [conversation, verified] The user must be authenticated first (ctx.verified_user_id must be set). If not, authenticate the user by email or by name plus zip code before continuing.

### return_delivered_order_items - return_delivered_order_items_order_belongs_to_user (all)
- [data, verified] The order's user id must equal the verified user id (checked from get_order_details). If not, deny the request.

### return_delivered_order_items - return_delivered_order_items_order_delivered (all)
- [data, verified] The order status must be 'delivered' (checked from get_order_details). If not, the order cannot be returned.

### return_delivered_order_items - return_delivered_order_items_items_in_order (all)
- [data, verified] Each item id in item_ids must be among the items ordered in this order (checked from get_order_details).

### return_delivered_order_items - return_delivered_order_items_user_provided_items (all)
- [conversation, verified] The item ids to return must be grounded in what the user stated or confirmed. Ask the user which items they want to return if not provided.

### return_delivered_order_items - return_delivered_order_items_payment_method_valid (any)
- [data, verified] payment_method_id equals the original payment method used for the order (checked from get_order_details).
- [data, verified] payment_method_id is a gift card that exists in the user's profile (checked from get_user_details).

### return_delivered_order_items - return_delivered_order_items_payment_provided_by_user (all)
- [conversation, verified] The payment_method_id must be grounded in what the user stated or confirmed. Ask the user which payment method should receive the refund if not provided.

### return_delivered_order_items - return_delivered_order_items_confirm_order_and_items (all)
- [conversation, verified] The user must reply with an explicit 'yes' to the agent's description of the return details. Ask for explicit confirmation if not received.
- [conversation, verified] The agent's message the user said yes to must mention the order id being returned.

### return_delivered_order_items - return_delivered_order_items_confirm_all_items_listed (all)
- [llm, llm] Before the return is confirmed, remind the user to confirm they have provided all items they want to return.

### transfer_to_human_agents - transfer_to_human_agents_scope_check (any)
- [conversation, verified] The user explicitly asked to be transferred to a human agent in the conversation.
- [llm, llm] The user's request cannot be handled with the available tools and the policy, for example it falls outside cancel/modify/return/exchange of the user's own orders, address changes, or profile and order information.

### transfer_to_human_agents - transfer_to_human_agents_authenticated_user (all)
- [conversation, verified] The user must be authenticated by locating their user id via email or name plus zip code before transfer.

### transfer_to_human_agents - transfer_to_human_agents_own_records_only (all)
- [llm, llm] The issue summarized for transfer must relate only to the authenticated user's own profile, orders, and requests, not to any other user.
