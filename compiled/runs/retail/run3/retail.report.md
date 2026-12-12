# Compiled policy: retail

- compiler model: `claude-haiku-5-5`
- policy sha: `2c9652afbce57d6e`
- rules: 70 | conditions: 91 {'data': 37, 'conversation': 45, 'llm': 9}
- verified checks: 80 | unverified (not enforced): 2
- compile cost: $0.133 in 167.1 s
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

### calculate - calculate_user_authenticated (all)
- [conversation, verified] The user identity must be established (ctx.verified_user_id is set) by locating the user id via email, or via name and zip code, before calling calculate.

### cancel_pending_order - cancel_pending_order_authenticated_user (all)
- [conversation, verified] ctx.verified_user_id must be set. If the user is not authenticated, first authenticate them via find_user_id_by_email or find_user_id_by_name_zip.

### cancel_pending_order - cancel_pending_order_own_order_only (all)
- [data, verified] The order's user id must equal the verified user id (checked via get_order_details). If it belongs to another user, deny the request.

### cancel_pending_order - cancel_pending_order_status_pending (all)
- [data, verified] The order status must be 'pending' (checked via get_order_details before cancelling). If it is 'processed', 'delivered', or 'cancelled', do not cancel.

### cancel_pending_order - cancel_pending_order_reason_allowed (any)
- [data, verified] The reason argument equals 'no longer needed'.
- [data, verified] The reason argument equals 'ordered by mistake'.

### cancel_pending_order - cancel_pending_order_order_id_grounded (all)
- [conversation, verified] ctx.user_mentioned(order_id) must hold; the order id must be grounded in the user's message or an agent-listed order.

### cancel_pending_order - cancel_pending_order_explicit_confirmation (all)
- [conversation, verified] The latest user message must be an explicit 'yes' to the cancellation details the agent just listed.
- [conversation, verified] The agent's message the user said yes to must mention both the order id and the cancellation reason.

### exchange_delivered_order_items - exchange_delivered_order_items_user_authenticated (all)
- [conversation, verified] The user identity must be authenticated first by locating the user id via email, or via name + zip code, even if the user already provided the user id.

### exchange_delivered_order_items - exchange_delivered_order_items_own_order_only (all)
- [data, verified] The order_id must belong to the verified user id (check with get_order_details or get_user_details). If it belongs to another user, deny the request.

### exchange_delivered_order_items - exchange_delivered_order_items_order_delivered (all)
- [data, verified] The order status must be 'delivered' (checked from get_order_details). Otherwise the exchange cannot be made.

### exchange_delivered_order_items - exchange_delivered_order_items_once_per_order (all)
- [data, verified] No exchange has already been executed for this order in this conversation or recorded on the order. If one has, deny the request.

### exchange_delivered_order_items - exchange_delivered_order_items_items_valid (all)
- [data, verified] Every id in item_ids must be an item of the given order (check with get_order_details).
- [data, verified] Every id in new_item_ids must be an available variant item (check with get_item_details).
- [data, verified] Each new item id must be the same product as the item it replaces, at the same list position, and must have a different option. Product type changes are not allowed.

### exchange_delivered_order_items - exchange_delivered_order_items_payment_method_valid (all)
- [conversation, verified] The user must have provided the payment method to use for the price difference.
- [data, verified] If the payment method is a gift card, its balance must cover the price difference. Check it from get_user_details.

### exchange_delivered_order_items - exchange_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to the exchange details the agent listed right before the call.
- [conversation, verified] The confirmed agent message must mention the order_id being exchanged.

### exchange_delivered_order_items - exchange_delivered_order_items_all_items_collected (all)
- [llm, llm] Before the call, remind the customer to confirm they have provided all items they want to exchange, and include the full list in item_ids and new_item_ids.

### find_user_id_by_name_zip - find_user_id_by_name_zip_authenticate_first (any)
- [data, verified] find_user_id_by_email must already have been executed in this conversation and must have failed to find the user (check ctx.times_executed('find_user_id_by_email') and the result).
- [conversation, unverified] The user must state that they cannot remember their email address before name plus zip can be used for authentication.

### find_user_id_by_name_zip - find_user_id_by_name_zip_user_provided_arguments (all)
- [conversation, verified] The first name, last name and zip code must all be stated by the user (ctx.user_mentioned(first_name, last_name, zip) must hold). Ask the user for any missing value.

### find_user_id_by_name_zip - find_user_id_by_name_zip_single_user_only (any)
- [conversation, verified] No user has been authenticated yet in this conversation (ctx.verified_user_id is None).
- [data, verified] If a user is already authenticated, the name and zip provided must belong to that same verified user id; otherwise deny the request.

### find_user_id_by_name_zip - find_user_id_by_name_zip_one_tool_call_at_a_time (all)
- [llm, llm] Make this lookup as the only tool call in this turn and do not send a user-facing message in the same turn.

### find_user_id_by_email - find_user_id_by_email_authenticate_first (all)
- [conversation, verified] The email passed to the lookup must be grounded in what the user provided in this conversation. If the user has not given an email, ask for it instead of making one up.

### find_user_id_by_email - find_user_id_by_email_serve_only_one_user (any)
- [conversation, verified] No user has been authenticated yet in this conversation (ctx.verified_user_id is None).
- [data, verified] The user id found for this email must equal the already verified user id (ctx.verified_user_id). Otherwise deny the request, since it concerns another user.

### get_order_details - get_order_details_user_authenticated (all)
- [conversation, verified] The user must be authenticated first, by email or by name plus zip code, even if they already provided a user id (ctx.verified_user_id must be set). If not, ask for their email or name and zip code and authenticate them first.

### get_order_details - get_order_details_order_belongs_to_verified_user (all)
- [data, verified] The order's user id must equal the authenticated user id (ctx.verified_user_id). If it belongs to another user, deny the request and do not share its details.

### get_order_details - get_order_details_order_id_grounded (all)
- [conversation, verified] The order_id must be mentioned by the user or obtained from a tool output in this conversation (ctx.user_mentioned(order_id)). Do not make up order ids; ask the user for the order id if it is unknown.

### get_product_details - get_product_details_rule_authenticated (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email, or via name + zip code. If not yet authenticated, ask for the email or name + zip code and authenticate before looking up product details.

### get_product_details - get_product_details_rule_product_info_scope (all)
- [llm, llm] The request must be for information about related products, not for a task outside the agent's scope. Otherwise deny the request or transfer it if it cannot be handled within scope.

### get_product_details - get_product_details_rule_product_id_grounded (all)
- [conversation, verified] The product_id must be provided by the user or taken from a prior tool output. Do not make up a product id; ask the user for it or look it up first.

### get_item_details - get_item_details_authenticated_user (all)
- [conversation, verified] The user identity must be authenticated first, by email or by name plus zip code, before calling get_item_details. If not authenticated, ask for email or name and zip code.

### get_item_details - get_item_details_scope_single_user (all)
- [conversation, unverified] The request must relate only to the authenticated user's own records or information. Deny requests for tasks related to any other user.

### get_item_details - get_item_details_grounded_item_id (all)
- [conversation, verified] The item_id must be provided by the user or obtained from a tool output in this conversation (such as order details). Do not make up item ids.

### get_item_details - get_item_details_within_scope (all)
- [llm, llm] The lookup must support a request to look up information about the user's orders or related products. If the request is outside the agent's scope, deny it or transfer to a human agent.

### get_user_details - get_user_details_rule_authenticated_first (all)
- [conversation, verified] The user identity must be verified through find_user_id_by_email or find_user_id_by_name_zip before calling get_user_details (ctx.verified_user_id must be set). If not, authenticate the user first by email or name plus zip code.

### get_user_details - get_user_details_rule_own_user_only (all)
- [conversation, verified] The user_id argument must equal the verified user id (ctx.verified_user_id). Do not look up any other user's details.

### list_all_product_types - list_all_product_types_authenticated_user (all)
- [conversation, verified] The user must be authenticated first. Ask for the email, or the first name, last name and zip code, and locate the user id before listing product types.

### list_all_product_types - list_all_product_types_in_scope (all)
- [llm, llm] The user's request must be for information about related products, which is within the agent's scope. Deny requests that fall outside the policy.

### modify_pending_order_address - modify_pending_order_address_user_authenticated (all)
- [conversation, verified] The user must first be authenticated by locating their user id via email, or via name + zip code (ctx.verified_user_id must be set). If not, authenticate the user before proceeding.

### modify_pending_order_address - modify_pending_order_address_order_belongs_to_user (all)
- [data, verified] The user id on the order (from get_order_details) must match the verified user id. If the order belongs to another user, deny the request.

### modify_pending_order_address - modify_pending_order_address_status_pending (all)
- [data, verified] The order status must be 'pending' (checked via get_order_details) before calling the tool. If it is not pending, deny the address change.

### modify_pending_order_address - modify_pending_order_address_explicit_confirmation (all)
- [conversation, verified] Before the update, list the action details (order id and new address) and obtain an explicit 'yes' from the user that mentions the order id.

### modify_pending_order_address - modify_pending_order_address_grounded_address (all)
- [conversation, verified] The address values (address1, city, state, country, zip) must be provided by the user or come from tool outputs; do not make up any address information.

### modify_pending_order_items - modify_pending_order_items_authentication (all)
- [conversation, verified] The user identity must already be authenticated by email or name plus zip code; ctx.verified_user_id must be set before modifying items.

### modify_pending_order_items - modify_pending_order_items_own_order (all)
- [data, verified] The order's user id must equal the authenticated user id (ctx.verified_user_id), checked via get_order_details. If not, deny the request.

### modify_pending_order_items - modify_pending_order_items_status_pending (all)
- [data, verified] The order status must be 'pending', checked via get_order_details before the action.

### modify_pending_order_items - modify_pending_order_items_only_once (all)
- [data, verified] modify_pending_order_items must not have already been executed successfully for this order id (ctx.times_executed must be 0).

### modify_pending_order_items - modify_pending_order_items_grounded_ids (all)
- [conversation, verified] The order id must be provided by the user or come from a record looked up in this conversation.
- [conversation, verified] The item ids to modify and the new item ids must be ones the user chose or that appear in records looked up in this conversation.

### modify_pending_order_items - modify_pending_order_items_explicit_confirmation (all)
- [conversation, verified] The user must have replied explicit yes to the agent's listed exchange details that mention the order id (ctx.confirmation_mentions(order_id)).

### modify_pending_order_items - modify_pending_order_items_complete_list (all)
- [llm, llm] Before calling, remind the customer to confirm they have provided all the items they want to modify, and collect every item into the lists.

### modify_pending_order_items - modify_pending_order_items_item_validity (all)
- [data, verified] Each entry of item_ids must be an item in the order's items, checked via get_order_details.
- [data, verified] Each entry of new_item_ids must be an available variant item, checked via get_item_details.
- [data, verified] Each new item must be the same product as the original item at the same list position; product type changes are not allowed.
- [data, verified] Each new item must have a different product option from the original item at the same list position.
- [data, verified] item_ids and new_item_ids must have the same length, with new_item_ids aligned position by position to item_ids.

### modify_pending_order_items - modify_pending_order_items_payment (all)
- [conversation, verified] The user must have provided the payment method id to pay or receive the refund of the price difference.
- [data, verified] The payment method id must belong to the authenticated user's profile, checked via get_user_details.
- [data, verified] If the payment method is a gift card, its balance must cover the price difference.

### modify_pending_order_payment - modify_pending_order_payment_authenticated_user (all)
- [conversation, verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before proceeding.

### modify_pending_order_payment - modify_pending_order_payment_own_order_only (all)
- [data, verified] The order's user id must equal the verified user id (checked from get_order_details against ctx.verified_user_id). If not, deny the request.

### modify_pending_order_payment - modify_pending_order_payment_status_pending (all)
- [data, verified] The order status must be 'pending' (check it with get_order_details before the call). If it is not pending, deny the modification.

### modify_pending_order_payment - modify_pending_order_payment_new_method_rules (all)
- [data, verified] The payment_method_id must differ from the order's original payment method (check get_order_details). If it is the same, ask the user to choose a different payment method.
- [data, verified] The payment_method_id must be a payment method listed in the user's profile (check get_user_details). If it is not, ask the user to choose one of their existing payment methods.

### modify_pending_order_payment - modify_pending_order_payment_gift_card_balance (all)
- [data, verified] If payment_method_id is a gift card, its balance must be enough to cover the order's total amount (check get_user_details or get_order_details). If not, deny the gift card option and let the user choose another method.

### modify_pending_order_payment - modify_pending_order_payment_explicit_confirmation (all)
- [conversation, verified] The user must explicitly answer 'yes' to the agent's description of the payment change. The description must name the order id and the new payment method id.
- [conversation, verified] The confirmed agent message must mention both the order_id and the payment_method_id being used in the call.

### modify_user_address - modify_user_address_authentication (all)
- [conversation, verified] The user must be authenticated first (ctx.verified_user_id must be set) by locating their user id via email, or via name + zip code, even if the user already provided the user id

### modify_user_address - modify_user_address_own_user_only (all)
- [conversation, verified] The user_id argument must equal the authenticated user id (ctx.verified_user_id); deny any request to modify the address of another user

### modify_user_address - modify_user_address_explicit_confirmation (all)
- [conversation, verified] The user must reply with an explicit 'yes' to the address change details the agent described
- [conversation, verified] The agent message the user confirmed must mention the address1, city, state, zip and country being set

### modify_user_address - modify_user_address_grounded_values (all)
- [conversation, verified] The address1, city, state, zip and country values must be provided by the user or grounded in records looked up in this conversation; do not make up address information

### modify_user_address - modify_user_address_list_details_before_action (all)
- [llm, llm] Before calling the tool, the agent must explain the full new default address that will be set and ask the user for explicit yes/no confirmation

### return_delivered_order_items - return_delivered_order_items_auth (all)
- [conversation, verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set) before any return is made.

### return_delivered_order_items - return_delivered_order_items_own_order (all)
- [data, verified] The order_id must belong to the verified user id (checked from get_order_details). If it belongs to another user, deny the request.

### return_delivered_order_items - return_delivered_order_items_status_delivered (all)
- [data, verified] The order status must be 'delivered' (checked from get_order_details). Otherwise the return cannot be made.

### return_delivered_order_items - return_delivered_order_items_items_in_order (all)
- [data, verified] Each item_id must appear among the items ordered in the order (checked from get_order_details).

### return_delivered_order_items - return_delivered_order_items_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to the return details the agent listed right before the call.
- [conversation, verified] The confirmed message must mention the order id and every item id being returned.

### return_delivered_order_items - return_delivered_order_items_payment_method_provided (all)
- [conversation, verified] The payment_method_id must be one the user provided, or one shown in the user's or order's records (ctx.user_mentioned).

### return_delivered_order_items - return_delivered_order_items_refund_destination (any)
- [data, verified] The payment_method_id is the original payment method of the order.
- [data, verified] The payment_method_id is an existing gift card in the user's profile.

### transfer_to_human_agents - transfer_to_human_agents_authenticated_user (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id must be set) by locating their user id via email or name + zip code before transferring. If not authenticated, authenticate the user first.

### transfer_to_human_agents - transfer_to_human_agents_request_outside_scope (all)
- [llm, llm] The user's request must be something that cannot be handled with the available tools and policy (cancel/modify/return/exchange orders, modify default address, or look up their own profile, orders, and products). If it can be handled, handle it instead of transferring.

### transfer_to_human_agents - transfer_to_human_agents_own_user_scope (all)
- [llm, llm] The issue being transferred must relate only to the authenticated user's own account and records; requests about any other user must be denied rather than transferred.
