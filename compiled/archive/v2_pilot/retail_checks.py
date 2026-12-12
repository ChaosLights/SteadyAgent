"""Checks compiled automatically from the retail policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule calculate_rule_authentication on calculate (ALL): The user must be authenticated before any calculation is made for them.
# [conversation/verified] The user identity must be authenticated first (ctx.verified_user_id must be set) by locating the user id via email or via name + zip code. If not authenticated, ask for email, or first name, last name and zip code, and locate the user id before calculating.
def calculate_cond_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule calculate_rule_single_user_scope on calculate (ALL): The calculation must serve only the authenticated user's own requests, not those of any other user.
# [llm/llm] The calculation must be part of a request related to the authenticated user only. Deny calculations tied to any other user's tasks or records.

# ---- rule cancel_pending_order_authenticated_user on cancel_pending_order (ALL): The user must be authenticated (user id located via email or name + zip code) before the order can be cancelled.
# [conversation/verified] The user must be authenticated first. If not, authenticate by locating the user id via email, or via name + zip code, before cancelling.
def cancel_pending_order_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule cancel_pending_order_own_order_only on cancel_pending_order (ALL): The order to cancel must belong to the authenticated user; requests about other users' records must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must match the authenticated user id (checked via get_order_details). If it does not, deny the request.
def cancel_pending_order_order_owned_by_verified_user(args, data, ctx):
    return data['order'] is None or data['order']['user_id'] == ctx.verified_user_id

# ---- rule cancel_pending_order_status_pending on cancel_pending_order (ALL): The order can only be cancelled if its status is 'pending', checked before the action.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (check it with get_order_details). If it is 'processed', 'delivered', or 'cancelled', the order cannot be cancelled.
def cancel_pending_order_status_is_pending(args, data, ctx):
    return data['order'] is None or data['order']['status'] == 'pending'

# ---- rule cancel_pending_order_reason_valid on cancel_pending_order (ALL): The cancellation reason must be either 'no longer needed' or 'ordered by mistake'.
# [data/verified] The reason argument must be exactly 'no longer needed' or 'ordered by mistake'. Other reasons are not acceptable and must be refused.
def cancel_pending_order_reason_in_allowed_list(args, data, ctx):
    return args.get('reason') in ['no longer needed', 'ordered by mistake']

# ---- rule cancel_pending_order_user_confirms_order_and_reason on cancel_pending_order (ALL): The user must confirm the order id and the cancellation reason before cancelling.
# [conversation/verified] The agent must have listed the order id and reason, and the user must have said yes to that message, so that the confirmation mentions both the order id and the reason.
def cancel_pending_order_confirmation_mentions_order_and_reason(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['reason'])

# ---- rule cancel_pending_order_explicit_yes_confirmation on cancel_pending_order (ALL): Explicit user confirmation (yes) is required before any database-updating action, including cancellation.
# [conversation/verified] The user must explicitly reply 'yes' to the cancellation details the agent listed. List the cancellation details and ask for explicit confirmation first.
def cancel_pending_order_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# ---- rule exchange_delivered_order_items_authenticated_user on exchange_delivered_order_items (ALL): The user must be authenticated before any exchange is made.
# [conversation/verified] The user identity must be authenticated (ctx.verified_user_id is set) by locating the user id via email or name plus zip code before exchanging items.
def exchange_delivered_order_items_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule exchange_delivered_order_items_own_order_only on exchange_delivered_order_items (ALL): The exchange may only be performed on an order that belongs to the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked via get_order_details or get_user_details). Otherwise deny the request.
def exchange_delivered_order_items_order_owned_by_user(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule exchange_delivered_order_items_order_status_delivered on exchange_delivered_order_items (ALL): The order must be in delivered status.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (checked via get_order_details). If it is not, the exchange cannot be done.
def exchange_delivered_order_items_status_is_delivered(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    return order['status'] == 'delivered'

# ---- rule exchange_delivered_order_items_once_per_order on exchange_delivered_order_items (ALL): Items in a delivered order can be exchanged only once.
# [data/verified] The exchange tool must not have already been executed successfully for this order_id (ctx.times_executed is 0).
def exchange_delivered_order_items_not_previously_exchanged(args, data, ctx):
    return ctx.times_executed('exchange_delivered_order_items', order_id=args['order_id']) == 0

# ---- rule exchange_delivered_order_items_explicit_confirmation on exchange_delivered_order_items (ALL): The agent must list the exchange details and obtain explicit user confirmation before the exchange.
# [conversation/verified] The user must explicitly reply yes to an agent message that lists the exchange details and mentions the order id.
def exchange_delivered_order_items_user_confirmed_order(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule exchange_delivered_order_items_items_collected on exchange_delivered_order_items (ALL): All items to be exchanged must be collected and confirmed by the user before the call.
# [llm/llm] Remind the user to confirm they have provided all items they want to exchange, and include the full list in the call.

# ---- rule exchange_delivered_order_items_item_lists_valid on exchange_delivered_order_items (ALL): Each item to be exchanged must belong to the order, and each new item must be an available item of the same product as the item it replaces.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch products = get_product_details({'product_id': 'item'}) for item in [it['product_id'] for it in data['order']['items']] if data['order'] else []
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] Every id in item_ids must be an item in the order (checked via get_order_details).
def exchange_delivered_order_items_items_in_order(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    ids = [it['item_id'] for it in order['items']]
    return all([i in ids for i in args['item_ids']])

# [data/verified] Each new_item_ids entry must be available and belong to the same product as the item at the same position in item_ids (checked via get_item_details and get_product_details), and must differ in option.
def exchange_delivered_order_items_new_items_same_product_available(args, data, ctx):
    order = data.get('order')
    new_items = data.get('new_items')
    products = data.get('products')
    if order is None or new_items is None or products is None:
        return True
    old_pid = {}
    old_opts = {}
    for it in order['items']:
        old_pid[it['item_id']] = it['product_id']
        old_opts[it['item_id']] = it['options']
    prod_map = {}
    for p in products:
        if p is not None:
            prod_map[p['product_id']] = p
    n = min(len(args['item_ids']), len(args['new_item_ids']), len(new_items))
    for i in range(n):
        old = args['item_ids'][i]
        new = args['new_item_ids'][i]
        rec = new_items[i]
        if rec is None:
            continue
        if not rec['available']:
            return False
        prod = prod_map.get(old_pid.get(old))
        if prod is None:
            continue
        if new not in prod['variants']:
            return False
        if rec['options'] == old_opts.get(old):
            return False
    return True

# [data/verified] item_ids and new_item_ids must have the same length so that they pair position by position.
def exchange_delivered_order_items_lists_same_length(args, data, ctx):
    return len(args['item_ids']) == len(args['new_item_ids'])

# ---- rule exchange_delivered_order_items_payment_method_valid on exchange_delivered_order_items (ALL): The user must provide a valid payment method to pay or receive the price difference.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The user must have chosen the payment method for the price difference.
def exchange_delivered_order_items_payment_method_provided(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# [data/verified] The payment_method_id must be one of the verified user's payment methods (checked via get_user_details).
def exchange_delivered_order_items_payment_method_belongs_to_user(args, data, ctx):
    user = data.get('user')
    if user is None:
        return True
    return args['payment_method_id'] in user['payment_methods']

# ---- rule exchange_delivered_order_items_gift_card_balance on exchange_delivered_order_items (ANY): If a gift card is used, its balance must cover the price difference.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] The chosen payment method is not a gift card.
def exchange_delivered_order_items_payment_not_gift_card(args, data, ctx):
    user = data.get('user')
    if user is None:
        return True
    method = user['payment_methods'].get(args['payment_method_id'])
    if method is None:
        return True
    return method['source'] != 'gift_card'

# [data/verified] The gift card balance must be at least the price difference (checked via get_user_details and calculate).
def exchange_delivered_order_items_gift_card_covers_difference(args, data, ctx):
    user = data.get('user')
    order = data.get('order')
    new_items = data.get('new_items')
    if user is None or order is None or new_items is None:
        return True
    method = user['payment_methods'].get(args['payment_method_id'])
    if method is None or method['source'] != 'gift_card':
        return True
    old_price = {}
    for it in order['items']:
        old_price[it['item_id']] = it['price']
    total_old = 0
    for i in args['item_ids']:
        total_old += old_price.get(i, 0)
    total_new = 0
    for rec in new_items:
        if rec is not None:
            total_new += rec['price']
    diff = total_new - total_old
    return method['balance'] >= diff

# ---- rule find_user_id_by_name_zip_email_first on find_user_id_by_name_zip (ANY): Locate the user by email first; use name and zip only if the user is not found by email or cannot remember their email.
# [data/verified] find_user_id_by_email must already have been executed in this conversation and returned that the user was not found (check ctx.executed_tools and the result of find_user_id_by_email).
def find_user_id_by_name_zip_email_already_failed(args, data, ctx):
    return ctx.times_executed("find_user_id_by_email") > 0

# [conversation/verified] The user must state that they cannot remember their email address before name and zip lookup is used.
def find_user_id_by_name_zip_user_cannot_recall_email(args, data, ctx):
    return ctx.user_mentioned("email")

# ---- rule find_user_id_by_name_zip_values_from_user on find_user_id_by_name_zip (ALL): The first name, last name and zip code used in the call must be provided by the user in the conversation; do not invent them.
# [conversation/verified] Ask the user for their first name, last name and zip code if they have not provided them, and only use values the user mentioned.
def find_user_id_by_name_zip_user_provided_identity_details(args, data, ctx):
    return ctx.user_mentioned(args["first_name"], args["last_name"], args["zip"])

# ---- rule find_user_id_by_name_zip_single_user_only on find_user_id_by_name_zip (ALL): Only one user may be helped per conversation; this lookup must not be used to identify a different user once a user is already authenticated.
# [conversation/verified] If a user is already authenticated (ctx.verified_user_id is set), do not look up another user; deny requests related to any other user.
def find_user_id_by_name_zip_no_prior_verified_user(args, data, ctx):
    return ctx.verified_user_id is None

# ---- rule find_user_id_by_name_zip_one_tool_call_at_a_time on find_user_id_by_name_zip (ALL): Make this tool call alone, without also responding to the user in the same turn.
# [llm/llm] Do not send a message to the user in the same turn as this tool call, and do not make more than one tool call at a time.

# ---- rule find_user_id_by_email_email_from_user on find_user_id_by_email (ALL): The email passed to the lookup must be one the user provided in the conversation; never invent or guess an email.
# [conversation/verified] The email argument must have been mentioned by the user (ctx.user_mentioned on the email value). If not, ask the user for their email or for their name and zip code.
def find_user_id_by_email_email_mentioned_by_user(args, data, ctx): return ctx.user_mentioned(args.get('email'))

# ---- rule find_user_id_by_email_single_user_only on find_user_id_by_email (ANY): Only one user may be helped per conversation, so the email lookup may only be used for the first authentication or for the already verified user.
#   fetch lookup = find_user_id_by_email({'email': "args['email']"})
# [conversation/verified] No user has been authenticated yet (ctx.verified_user_id is None).
def find_user_id_by_email_not_yet_authenticated(args, data, ctx): return ctx.verified_user_id is None

# [data/unverified] The user id returned for this email must equal ctx.verified_user_id; otherwise deny the request as it concerns another user.
def find_user_id_by_email_matches_verified_user(args, data, ctx): rec = data.get('lookup'); return rec is None or rec == ctx.verified_user_id

# ---- rule get_order_details_rule_authenticated_user on get_order_details (ALL): The user must be authenticated (user id established by find_user_id_by_email or find_user_id_by_name_zip) before looking up any order.
# [conversation/verified] The user identity must be authenticated first (ctx.verified_user_id must be set). If not, ask for email, or name and zip code, and locate the user id before looking up the order.
def get_order_details_cond_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_order_details_rule_own_order_only on get_order_details (ALL): The order being looked up must belong to the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The user id on the order (checked from get_order_details) must equal the authenticated user id. If it belongs to another user, deny the request.
def get_order_details_cond_order_belongs_to_verified_user(args, data, ctx):
    rec = data.get('order')
    if rec is None:
        return True
    if 'returns' in rec:
        rec = rec['returns']
    if rec is None:
        return True
    return rec.get('user_id') == ctx.verified_user_id

# ---- rule get_order_details_rule_one_tool_call_at_a_time on get_order_details (ALL): Only one tool call may be made at a time, and no user-facing response may be included in the same turn as a tool call.
# [llm/llm] Make only this single tool call in this turn; do not also write a message to the user in the same turn.

# ---- rule get_product_details_user_authenticated on get_product_details (ALL): The user must be authenticated (verified user id established) before looking up product details.
# [conversation/verified] The user identity must be authenticated by email or by name plus zip code before any product lookup. If not authenticated, ask the user for their email or name and zip code first.
def get_product_details_verified_user_exists(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_product_details_within_scope on get_product_details (ALL): The product lookup must serve the authenticated user's own information request about related products.
# [llm/llm] The product being looked up must be related to the authenticated user's request for product information (for example a product in their orders or a product they asked about). Do not look up products for unrelated purposes or make up product ids.

# ---- rule get_item_details_user_authenticated on get_item_details (ALL): The user must be authenticated (verified user id established via find_user_id_by_email or find_user_id_by_name_zip) before looking up item details.
# [conversation/verified] The user identity must be authenticated first (ctx.verified_user_id must be set). If not, authenticate the user by email, or by name and zip code, before calling get_item_details.
def get_item_details_user_authenticated_cond(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_item_details_within_user_scope on get_item_details (ALL): Item details may only be looked up to serve the authenticated user's own requests for product information.
# [llm/llm] The item lookup must serve a product information request from the authenticated user, not a task for any other user. Deny requests related to other users.

# ---- rule get_user_details_authenticated_user on get_user_details (ALL): The user must be authenticated before any user details are looked up.
# [conversation/verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before calling get_user_details.
def get_user_details_auth_done(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_user_details_own_record_only on get_user_details (ALL): Only the authenticated user's own record may be retrieved.
# [conversation/verified] The user_id argument must equal the authenticated user id (ctx.verified_user_id). Requests about any other user must be denied.
def get_user_details_user_id_matches_verified(args, data, ctx): return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule get_user_details_within_scope on get_user_details (ALL): The lookup must serve a request for information about the user's own profile or orders.
# [llm/llm] The user's request must be for information about their own profile, orders, or related products. Requests outside this scope must be denied or transferred.

# ---- rule list_all_product_types_user_authenticated on list_all_product_types (ALL): The user must be authenticated (verified user id established via email or name + zip code) before listing product types.
# [conversation/verified] The user identity must be authenticated first by locating their user id via email, or via name + zip code. If not authenticated, ask for email or name and zip code and authenticate before calling this tool.
def list_all_product_types_auth_established(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule list_all_product_types_within_scope on list_all_product_types (ALL): Listing product types is only allowed as product information lookup for the authenticated user's request.
# [llm/llm] The request must be for product information that helps the authenticated user; if it is unrelated to the agent's supported tasks, deny it or transfer to a human agent if it cannot be handled within scope.

# ---- rule modify_pending_order_address_rule_authenticated on modify_pending_order_address (ALL): The user must be authenticated before modifying an order address.
# [conversation/verified] The user must be authenticated first (ctx.verified_user_id must be set) by locating their user id via email or via name + zip code. If not, authenticate the user before proceeding.
def modify_pending_order_address_cond_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_address_rule_own_order on modify_pending_order_address (ALL): The order must belong to the authenticated user; requests about other users' orders must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked from get_order_details). If not, deny the request.
def modify_pending_order_address_cond_own_order(args, data, ctx):
    rec = data['order']
    if rec is None:
        return True
    return rec['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_address_rule_pending_status on modify_pending_order_address (ALL): The order must have status 'pending'.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked from get_order_details). If it is not, the address cannot be modified.
def modify_pending_order_address_cond_pending(args, data, ctx):
    rec = data['order']
    if rec is None:
        return True
    return rec['status'] == 'pending'

# ---- rule modify_pending_order_address_rule_explicit_confirmation on modify_pending_order_address (ALL): The user must explicitly confirm with 'yes' after the action details are listed.
# [conversation/verified] The latest user message must be an explicit 'yes' to the address modification details described by the agent. Otherwise, list the details and ask for confirmation.
def modify_pending_order_address_cond_yes(args, data, ctx):
    return ctx.user_confirmed

# ---- rule modify_pending_order_address_rule_confirm_order_id on modify_pending_order_address (ALL): The confirmed action details must include the order id.
# [conversation/verified] The agent's message that the user said 'yes' to must mention the order id being modified.
def modify_pending_order_address_cond_confirm_order_id(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule modify_pending_order_address_rule_confirm_address on modify_pending_order_address (ALL): The confirmed action details must include the new address.
# [conversation/verified] The agent's message that the user said 'yes' to must list the new address (address1, city, and zip) being applied.
def modify_pending_order_address_cond_confirm_address(args, data, ctx):
    return ctx.confirmation_mentions(args['address1'], args['city'], args['zip'])

# ---- rule modify_pending_order_address_rule_address_from_user on modify_pending_order_address (ALL): The new address must come from the user or tools, not be invented.
# [llm/llm] All address fields (address1, address2, city, state, country, zip) must be provided by the user in the conversation; do not make up any address information. Use an empty string for address2 if the user gives none.

# ---- rule modify_pending_order_items_authenticated on modify_pending_order_items (ALL): The user must be authenticated before any order modification.
# [conversation/verified] The user must be authenticated by email or by name plus zip code before this tool is called. If not, authenticate the user first.
def modify_pending_order_items_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_items_order_owned_by_user on modify_pending_order_items (ALL): Only the authenticated user's own orders may be modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the authenticated user id (checked via get_order_details). If it does not, deny the request.
def modify_pending_order_items_owner_matches(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_items_order_pending on modify_pending_order_items (ALL): Only pending orders can have items modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked via get_order_details) before modifying items.
def modify_pending_order_items_status_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_items_called_once on modify_pending_order_items (ALL): Item modification can be executed only once per order.
# [data/verified] modify_pending_order_items must not have already been executed successfully for this order_id.
def modify_pending_order_items_not_previously_executed(args, data, ctx):
    return ctx.times_executed('modify_pending_order_items', order_id=args['order_id']) == 0

# ---- rule modify_pending_order_items_explicit_confirmation on modify_pending_order_items (ALL): The user must explicitly confirm the modification details before the update.
# [conversation/verified] The user must reply with an explicit 'yes' to the agent's description of the item modification that mentions the order id.
def modify_pending_order_items_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule modify_pending_order_items_same_product_different_option on modify_pending_order_items (ALL): Each new item must be an available variant of the same product type as the original item, with different options.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch products = get_product_details({'product_id': "item['product_id']"}) for item in [] if data['order'] is None else data['order']['items']
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] Each new_item_id must belong to the same product as the corresponding item_id (checked via get_item_details and get_product_details). If not, deny the change.
def modify_pending_order_items_same_product_type(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    prods = data['products']
    orig = args['item_ids']
    news = args['new_item_ids']
    if len(orig) != len(news):
        return True
    for i in range(len(orig)):
        pid = None
        for k in range(len(order['items'])):
            if order['items'][k]['item_id'] == orig[i]:
                pid = order['items'][k]['product_id']
        if pid is None:
            continue
        for p in prods:
            if p is not None and p['product_id'] == pid:
                if news[i] not in p['variants']:
                    return False
    return True

# [data/verified] Each new_item_id must have different product options from its corresponding item_id.
def modify_pending_order_items_different_option(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    new_items = data['new_items']
    for i in range(len(args['item_ids'])):
        oid = args['item_ids'][i]
        orig_opts = None
        for k in range(len(order['items'])):
            if order['items'][k]['item_id'] == oid:
                orig_opts = order['items'][k]['options']
        if i >= len(new_items):
            continue
        new = new_items[i]
        if orig_opts is None or new is None:
            continue
        if new['options'] == orig_opts:
            return False
    return True

# ---- rule modify_pending_order_items_new_items_available on modify_pending_order_items (ALL): New items must be available in inventory.
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] Each new_item_id must have availability (checked via get_item_details). If not available, tell the user it cannot be selected.
def modify_pending_order_items_new_item_in_stock(args, data, ctx):
    for rec in data['new_items']:
        if rec is not None and not rec['available']:
            return False
    return True

# ---- rule modify_pending_order_items_positional_lists on modify_pending_order_items (ALL): The item lists must correspond position by position.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] item_ids and new_item_ids must have the same length, and each new_item_id must match the item_id in the same position. item_ids must belong to the order.
def modify_pending_order_items_lists_aligned(args, data, ctx):
    if len(args['item_ids']) != len(args['new_item_ids']):
        return False
    order = data['order']
    if order is None:
        return True
    ids = [it['item_id'] for it in order['items']]
    for oid in args['item_ids']:
        if oid not in ids:
            return False
    return True

# ---- rule modify_pending_order_items_payment_method_valid on modify_pending_order_items (ALL): The price difference must be settled with a payment method belonging to the user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] payment_method_id must be a payment method in the authenticated user's profile (checked via get_user_details).
def modify_pending_order_items_payment_on_file(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['payment_method_id'] in user['payment_methods']

# ---- rule modify_pending_order_items_gift_card_balance on modify_pending_order_items (ALL): A gift card used for the price difference must cover it.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] If the payment method is a gift card, its balance must be at least the price difference (checked via get_user_details).
def modify_pending_order_items_gift_card_covers_difference(args, data, ctx):
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    pm = user['payment_methods']
    if args['payment_method_id'] not in pm:
        return True
    method = pm[args['payment_method_id']]
    if method['source'] != 'gift_card':
        return True
    orig_total = 0
    for oid in args['item_ids']:
        for k in range(len(order['items'])):
            if order['items'][k]['item_id'] == oid:
                orig_total += order['items'][k]['price']
    new_total = 0
    for rec in data['new_items']:
        if rec is None:
            return True
        new_total += rec['price']
    diff = new_total - orig_total
    return method.get('balance', 0.0) >= diff

# ---- rule modify_pending_order_items_complete_list on modify_pending_order_items (ALL): The agent must confirm the list of items to modify is complete.
# [llm/llm] Before calling the tool, remind the user to confirm they have provided all items they want to modify, and collect all items into one list.

# ---- rule modify_pending_order_payment_authenticated_user on modify_pending_order_payment (ALL): The user must be authenticated (user id located via email, or via name and zip code) before the payment method of an order is modified.
# [conversation/verified] The user must be authenticated first. If not, locate the user id via email or via name and zip code before proceeding.
def modify_pending_order_payment_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_payment_own_order_only on modify_pending_order_payment (ALL): The order must belong to the authenticated user; requests about another user's orders must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the authenticated user id (check with get_order_details). If not, deny the request.
def modify_pending_order_payment_order_owned_by_verified_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_payment_status_pending on modify_pending_order_payment (ALL): Only pending orders can have their payment method modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (check with get_order_details). If it is not, the payment cannot be modified.
def modify_pending_order_payment_order_status_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_payment_different_method on modify_pending_order_payment (ALL): The user can only choose a single payment method that is different from the original payment method of the order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The payment_method_id must differ from the order's original payment method (check with get_order_details). If it is the same, ask the user to choose a different payment method.
def modify_pending_order_payment_new_method_differs_from_original(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    for p in order['payment_history']:
        if p['transaction_type'] == 'payment':
            if p['payment_method_id'] == args['payment_method_id']:
                return False
    return True

# ---- rule modify_pending_order_payment_gift_card_balance on modify_pending_order_payment (ANY): If the new payment method is a gift card, it must have enough balance to cover the order total.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The new payment method is not a gift card (its id does not start with 'gift_card').
def modify_pending_order_payment_not_gift_card(args, data, ctx):
    return not args['payment_method_id'].startswith('gift_card')

# [data/verified] If the new payment method is a gift card, its balance must be at least the order total (check with get_order_details or get_user_details). If not, tell the user the gift card balance is insufficient.
def modify_pending_order_payment_gift_card_sufficient_balance(args, data, ctx):
    pm = args['payment_method_id']
    if not pm.startswith('gift_card'):
        return True
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    methods = user['payment_methods']
    if pm not in methods:
        return True
    total = 0
    for item in order['items']:
        total += item['price']
    return methods[pm]['balance'] >= total

# ---- rule modify_pending_order_payment_explicit_confirmation on modify_pending_order_payment (ALL): The agent must list the payment modification details and receive an explicit 'yes' from the user before calling the tool.
# [conversation/verified] The user must explicitly confirm with 'yes' to the payment modification the agent just described, and that description must mention the order id. Otherwise ask for explicit confirmation.
def modify_pending_order_payment_user_explicit_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule modify_pending_order_payment_once_per_order on modify_pending_order_payment (ALL): Exchange or modify order tools can only be called once per order, so the payment modification must not have already been executed for this order.
# [data/verified] The modify_pending_order_payment tool must not have already been executed successfully for this order (check with the execution tracker). If it has, deny the request.
def modify_pending_order_payment_not_previously_executed(args, data, ctx):
    return ctx.times_executed('modify_pending_order_payment', order_id=args['order_id']) == 0

# ---- rule modify_user_address_authenticated_user on modify_user_address (ALL): The user must be authenticated before the default address can be modified.
# [conversation/verified] The user must first be authenticated by locating their user id via email, or via name + zip code. If not authenticated, ask for email or name and zip code and look up the user id first.
def modify_user_address_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_user_address_own_user_only on modify_user_address (ALL): The address change must be for the authenticated user's own profile only.
# [data/verified] The user_id argument must equal the authenticated user id (ctx.verified_user_id). If it does not, deny the request because only one user can be helped per conversation.
def modify_user_address_user_id_matches_verified(args, data, ctx):
    return ctx.verified_user_id is not None and args.get("user_id") == ctx.verified_user_id

# ---- rule modify_user_address_explicit_confirmation on modify_user_address (ALL): The user must explicitly confirm the address change before it is made.
# [conversation/verified] The user must explicitly reply 'yes' to the address change the agent described immediately before.
def modify_user_address_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The address the user said yes to must be listed in the agent's message, including address1, city and zip.
def modify_user_address_confirmation_mentions_address(args, data, ctx):
    return ctx.confirmation_mentions(args.get("address1"), args.get("city"), args.get("zip"))

# ---- rule modify_user_address_details_from_user on modify_user_address (ALL): The new address values must come from the user or tools, not be invented by the agent.
# [llm/llm] All address fields (address1, address2, city, state, country, zip) must be provided by the user or come from tool outputs. Do not make up any information or procedures; ask the user for any missing field.

# ---- rule return_delivered_order_items_authenticated on return_delivered_order_items (ALL): The user must be authenticated (user id located via email, or via name plus zip code) before the return is processed.
# [conversation/verified] ctx.verified_user_id must be set. If it is not, authenticate the user first by email or by name plus zip code.
def return_delivered_order_items_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule return_delivered_order_items_own_order_only on return_delivered_order_items (ALL): The order must belong to the authenticated user. Requests about other users' orders must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked from get_order_details). If not, deny the request.
def return_delivered_order_items_order_owned_by_user(args, data, ctx): return data['order'] is None or data['order']['user_id'] == ctx.verified_user_id

# ---- rule return_delivered_order_items_status_delivered on return_delivered_order_items (ALL): The order must be in 'delivered' status before items can be returned.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (checked from get_order_details). Otherwise the return cannot be made.
def return_delivered_order_items_order_status_delivered(args, data, ctx): return data['order'] is None or data['order']['status'] == 'delivered'

# ---- rule return_delivered_order_items_items_in_order on return_delivered_order_items (ALL): Every item to be returned must be an item of the order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] Each item id in item_ids must appear among the items of the order (checked from get_order_details).
def return_delivered_order_items_item_ids_belong_to_order(args, data, ctx): return data['order'] is None or all([i in [it['item_id'] for it in data['order']['items']] for i in args['item_ids']])

# ---- rule return_delivered_order_items_explicit_confirmation on return_delivered_order_items (ALL): The user must explicitly confirm (yes) the order id and the list of items to be returned before the return is processed.
# [conversation/verified] The agent must list the return details (order id and items) and obtain an explicit 'yes' from the user. The confirmation must mention the order id and the item ids.
def return_delivered_order_items_user_said_yes(args, data, ctx): return ctx.confirmation_mentions(*([args['order_id']] + list(args['item_ids'])))

# ---- rule return_delivered_order_items_payment_method_provided on return_delivered_order_items (ALL): The user must provide a payment method to receive the refund.
# [conversation/verified] The user must choose the payment method that will receive the refund. Ask the user for it if they have not provided one.
def return_delivered_order_items_user_provided_payment_method(args, data, ctx): return bool(args.get('payment_method_id'))

# ---- rule return_delivered_order_items_refund_destination on return_delivered_order_items (ANY): The refund must go either to the order's original payment method or to an existing gift card of the user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] payment_method_id must equal the original payment method of the order (checked from get_order_details).
def return_delivered_order_items_payment_is_original(args, data, ctx): return data['order'] is None or any([p['payment_method_id'] == args['payment_method_id'] and p['transaction_type'] == 'payment' for p in data['order']['payment_history']])

# [data/verified] payment_method_id must be an existing gift card in the user's profile (checked from get_user_details).
def return_delivered_order_items_payment_is_existing_gift_card(args, data, ctx): return data['user'] is None or (data['user']['payment_methods'].get(args['payment_method_id']) is not None and data['user']['payment_methods'].get(args['payment_method_id']).get('source') == 'gift_card')

# ---- rule transfer_to_human_agents_rule_authentication on transfer_to_human_agents (ALL): The user must be authenticated (ctx.verified_user_id set) before a transfer to a human agent.
# [conversation/verified] The user must first be authenticated by locating their user id via email or via name + zip code. If not authenticated, authenticate the user before any transfer.
def transfer_to_human_agents_cond_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule transfer_to_human_agents_rule_out_of_scope on transfer_to_human_agents (ALL): The transfer is only allowed when the request cannot be handled within the agent's scope.
# [llm/llm] Confirm that the user's request cannot be handled with the agent's allowed actions and tools (cancel/modify pending orders, return/exchange delivered orders, modify default address, provide information about the user's profile, orders and products). If it can be handled within scope, handle it instead of transferring.

# ---- rule transfer_to_human_agents_rule_own_records_only on transfer_to_human_agents (ALL): The issue being transferred must concern only the authenticated user's own records.
# [conversation/verified] The request must not concern any other user. Requests for tasks related to another user must be denied, not transferred.
def transfer_to_human_agents_cond_own_user_only(args, data, ctx): s = str(args.get('summary') or '').lower(); markers = ['another customer', 'other customer', 'another user', 'other user', "someone else's", 'another person', 'other person', 'another account', 'other account']; return not any(m in s for m in markers)
