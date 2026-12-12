"""Checks compiled automatically from the retail policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule calculate_rule_authentication on calculate (ALL): The user must be authenticated before any calculation is performed for them.
# [conversation/verified] The user must be authenticated first: ctx.verified_user_id must be set by locating their user id via email or via name + zip code before calling calculate.
def calculate_cond_user_authenticated(args, data, ctx): return bool(ctx.verified_user_id)

# ---- rule calculate_rule_single_user_scope on calculate (ALL): The calculation must serve only the authenticated user's tasks, not those of any other user.
# [llm/llm] The calculation must relate to the authenticated user's own request; if it is part of a task for a different user, deny that request instead of calculating.

# ---- rule cancel_pending_order_authenticated_user on cancel_pending_order (ALL): The user must be authenticated before the order is cancelled.
# [conversation/verified] The user must have been authenticated by email or by name plus zip code, so ctx.verified_user_id must be set. If not, authenticate the user first.
def cancel_pending_order_user_authenticated(args, data, ctx):
    return bool(ctx.verified_user_id)

# ---- rule cancel_pending_order_own_order_only on cancel_pending_order (ALL): The order to cancel must belong to the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal ctx.verified_user_id, as checked via get_order_details or get_user_details. If it belongs to another user, deny the request.
def cancel_pending_order_order_belongs_to_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule cancel_pending_order_status_pending on cancel_pending_order (ALL): The order must be in pending status before it can be cancelled.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked via get_order_details before cancelling). Otherwise the order cannot be cancelled.
def cancel_pending_order_status_is_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule cancel_pending_order_valid_reason on cancel_pending_order (ALL): The cancellation reason must be one of the two accepted reasons.
# [data/verified] The reason argument must be exactly 'no longer needed' or 'ordered by mistake'. Other reasons are not acceptable.
def cancel_pending_order_reason_allowed(args, data, ctx):
    return args.get('reason') in ['no longer needed', 'ordered by mistake']

# ---- rule cancel_pending_order_details_listed on cancel_pending_order (ALL): The agent must list the cancellation details before asking for confirmation.
# [llm/llm] Before asking for confirmation, the agent must list the action details (order id, reason, refund method) to the user.

# ---- rule cancel_pending_order_explicit_confirmation on cancel_pending_order (ALL): The user must explicitly confirm with 'yes' before the cancellation is executed.
# [conversation/verified] The latest user message must be an explicit 'yes' to the cancellation the agent described. If not, ask for explicit confirmation.
def cancel_pending_order_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed)

# ---- rule cancel_pending_order_confirmed_order_and_reason on cancel_pending_order (ALL): The user must confirm the order id and the reason for cancellation.
# [conversation/verified] The user's 'yes' must be to a message that mentions the order id and the cancellation reason (ctx.confirmation_mentions(order_id, reason)).
def cancel_pending_order_confirmation_mentions_order_and_reason(args, data, ctx):
    return bool(ctx.confirmation_mentions(args['order_id'], args['reason']))

# ---- rule exchange_delivered_order_items_authenticated_user on exchange_delivered_order_items (ALL): The user must be authenticated by user id via email or name + zip code before the exchange is processed.
# [conversation/verified] The user must first be authenticated (ctx.verified_user_id must be set) by locating their user id via email or name + zip code. If not, authenticate the user first.
def exchange_delivered_order_items_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule exchange_delivered_order_items_own_order_only on exchange_delivered_order_items (ALL): The order to be exchanged must belong to the authenticated user; requests for other users' tasks must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked via get_order_details). If not, deny the request.
def exchange_delivered_order_items_order_owner_matches(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o['user_id'] == ctx.verified_user_id

# ---- rule exchange_delivered_order_items_status_delivered on exchange_delivered_order_items (ALL): Only delivered orders can be exchanged.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (checked via get_order_details). Otherwise the exchange cannot be done.
def exchange_delivered_order_items_order_is_delivered(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o['status'] == 'delivered'

# ---- rule exchange_delivered_order_items_once_per_order on exchange_delivered_order_items (ALL): Exchange can only be called once per order.
# [conversation/verified] No prior successful exchange_delivered_order_items call may exist for this order (ctx.times_executed for this order_id must be 0).
def exchange_delivered_order_items_not_previously_exchanged(args, data, ctx):
    return ctx.times_executed('exchange_delivered_order_items', order_id=args['order_id']) == 0

# ---- rule exchange_delivered_order_items_explicit_confirmation on exchange_delivered_order_items (ALL): The agent must list the exchange details and obtain explicit user confirmation (yes) before calling the tool.
# [conversation/verified] The user must explicitly reply 'yes' to the exchange details the agent just listed, and those details must mention the order id.
def exchange_delivered_order_items_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule exchange_delivered_order_items_all_items_collected on exchange_delivered_order_items (ALL): All items to be exchanged must be collected into one list before the call, and the user must confirm they have provided all items.
# [llm/llm] Remind the customer to confirm they have provided all items they want to exchange, and make sure the full list is collected before calling the tool.

# ---- rule exchange_delivered_order_items_items_in_order on exchange_delivered_order_items (ALL): Every item id to be exchanged must be an item in the order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] Each id in item_ids must appear in the order's items (checked via get_order_details).
def exchange_delivered_order_items_item_ids_belong_to_order(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    ids = [it['item_id'] for it in o['items']]
    for iid in args['item_ids']:
        if iid not in ids:
            return False
    return True

# ---- rule exchange_delivered_order_items_new_items_valid on exchange_delivered_order_items (ALL): Each new item must be available, of the same product as the item it replaces, and a different option.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
#   fetch products = get_product_details({'product_id': "item['product_id']"}) for item in data['order']['items'] if data['order'] else []
# [data/verified] Each new_item_id must be available (checked via get_item_details).
def exchange_delivered_order_items_new_item_available(args, data, ctx):
    for n in data['new_items']:
        if n is not None and n['available'] is not True:
            return False
    return True

# [data/unverified] Each new_item_id must belong to the same product as the item it replaces at the same list position; product type changes are not allowed (checked via get_item_details and get_product_details).
def exchange_delivered_order_items_same_product_type(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    pmap = {}
    for p in data['products']:
        if p is not None:
            pmap[p['product_id']] = p
    for k in range(min(len(args['item_ids']), len(args['new_item_ids']))):
        orig_pid = None
        for it in order['items']:
            if it['item_id'] == args['item_ids'][k]:
                orig_pid = it['product_id']
        if orig_pid is None:
            continue
        new_id = args['new_item_ids'][k]
        for pid in pmap:
            if pid != orig_pid and new_id in pmap[pid]['variants']:
                return False
        if orig_pid in pmap and new_id not in pmap[orig_pid]['variants']:
            return False
    return True

# ---- rule exchange_delivered_order_items_payment_method_valid on exchange_delivered_order_items (ALL): The user must provide a valid payment method to pay or receive the price difference.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] The payment_method_id must be provided by the user and must belong to the user's profile or order payment methods (checked via get_user_details or get_order_details).
def exchange_delivered_order_items_payment_method_provided(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    if args['payment_method_id'] in u['payment_methods']:
        return True
    o = data['order']
    if o is not None:
        for p in o['payment_history']:
            if p['payment_method_id'] == args['payment_method_id']:
                return True
    return False

# [data/verified] If the payment method is a gift card, its balance must cover the price difference.
def exchange_delivered_order_items_gift_card_balance_sufficient(args, data, ctx):
    u = data['user']
    order = data['order']
    if u is None or order is None:
        return True
    pm = u['payment_methods'].get(args['payment_method_id'])
    if pm is None:
        return True
    if pm['source'] != 'gift_card':
        return True
    new_total = 0
    for n in data['new_items']:
        if n is None:
            return True
        new_total += n['price']
    old_total = 0
    for iid in args['item_ids']:
        for it in order['items']:
            if it['item_id'] == iid:
                old_total += it['price']
    diff = new_total - old_total
    return pm['balance'] >= diff

# ---- rule exchange_delivered_order_items_list_lengths_match on exchange_delivered_order_items (ALL): item_ids and new_item_ids must be parallel lists of equal length.
# [data/verified] item_ids and new_item_ids must have the same length, with each new item id at the same position matching the item id.
def exchange_delivered_order_items_parallel_lists(args, data, ctx):
    return len(args['item_ids']) == len(args['new_item_ids'])

# ---- rule find_user_id_by_name_zip_email_lookup_first on find_user_id_by_name_zip (ANY): Only call find_user_id_by_name_zip after the email lookup has failed to find the user or the user cannot remember their email. Otherwise, locate the user by email first.
# [data/verified] find_user_id_by_email must already have been called and returned a not-found error for this user. If it has not, call find_user_id_by_email first.
def find_user_id_by_name_zip_email_lookup_failed(args, data, ctx): return ctx.times_executed('find_user_id_by_email') > 0 or ctx.user_mentioned('email')

# [conversation/verified] The user must state that they cannot remember their email address. If they can provide it, use find_user_id_by_email instead.
def find_user_id_by_name_zip_user_cannot_recall_email(args, data, ctx): return ctx.user_mentioned('remember') or ctx.user_mentioned('recall')

# ---- rule find_user_id_by_name_zip_user_provided_details on find_user_id_by_name_zip (ALL): The first name, last name, and zip code passed to the tool must all be explicitly provided by the user in the conversation. Do not invent or assume any of them.
# [conversation/verified] Ask the user for their first name, last name, and zip code if any of them has not been provided. Do not make them up.
def find_user_id_by_name_zip_details_mentioned_by_user(args, data, ctx): return ctx.user_mentioned(args.get('first_name'), args.get('last_name'), args.get('zip'))

# ---- rule find_user_id_by_name_zip_single_user_only on find_user_id_by_name_zip (ALL): Only authenticate one user per conversation. If a different user has already been authenticated, deny the request instead of looking up another user.
# [llm/llm] If a user is already verified, the name and zip provided must belong to that same user. Otherwise, deny the request to serve a different user.

# ---- rule find_user_id_by_email_authenticate_with_user_email on find_user_id_by_email (ALL): Authenticate the user at the start of the conversation by looking up their user id via the email they provided.
#   fetch verified_user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The email argument must be an email the user actually provided in the conversation (check with ctx.user_mentioned). Do not make up or assume an email.
def find_user_id_by_email_email_mentioned_by_user(args, data, ctx):
    return bool(ctx.user_mentioned(args.get('email')))

# [conversation/verified] Only one user may be helped per conversation. If a user is already verified, this lookup must not be used to switch to a different user.
def find_user_id_by_email_no_conflicting_verified_user(args, data, ctx):
    rec = data.get('verified_user')
    if ctx.verified_user_id is None or rec is None:
        return True
    return rec.get('email') == args.get('email')

# [llm/llm] The email must belong to the user who is making the request in this conversation. If the request concerns another person's account, deny it.

# [llm/llm] Make only one tool call at a time and do not send a message to the user in the same turn as a tool call.

# ---- rule get_order_details_user_authenticated on get_order_details (ALL): The user must be authenticated before any order details are looked up.
# [conversation/verified] The user must be authenticated first, by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before looking up the order.
def get_order_details_user_authenticated_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_order_details_order_belongs_to_verified_user on get_order_details (ALL): The order must belong to the authenticated user, and only that user's orders may be looked up.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the authenticated user's id (ctx.verified_user_id), as checked from the order record. If it belongs to another user, deny the request.
def get_order_details_order_owner_matches_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule get_product_details_user_authenticated on get_product_details (ALL): The user must be authenticated before product information is looked up.
# [conversation/verified] The user must first be authenticated by locating their user id via email, or via name + zip code. Ask for the email, or the name and zip code, before looking up product details.
def get_product_details_user_is_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_product_details_product_id_not_item_id on get_product_details (ALL): The product_id argument must be a product id, not an item id.
# [llm/llm] Use the product id (for example '6086499569') as product_id. Do not pass a variant item id, because product ids and item ids have no relation.

# ---- rule get_item_details_rule_authenticated_user on get_item_details (ALL): The user must be authenticated before any product or item information is looked up.
# [conversation/verified] The user must be authenticated first by locating their user id via email, or via name plus zip code (ctx.verified_user_id must be set). If not, ask for the email, or the name and zip code, and authenticate before looking up the item.
def get_item_details_cond_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_user_details_authentication_required on get_user_details (ALL): The user must be authenticated (user id located via email or name + zip code) before get_user_details is called.
# [conversation/verified] The user must first be authenticated by locating their user id via email or via name + zip code. If not yet authenticated, ask for email or name + zip code and locate the user id first.
def get_user_details_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_user_details_own_record_only on get_user_details (ALL): get_user_details may only be called for the authenticated user's own user id.
# [conversation/verified] The user_id argument must equal the authenticated user's verified user id. Requests about any other user must be denied.
def get_user_details_user_id_matches_verified_user(args, data, ctx): return args.get('user_id') == ctx.verified_user_id

# [llm/llm] The user's request must be for information about their own profile or orders. Otherwise, deny it or transfer if out of scope.

# ---- rule list_all_product_types_requires_authentication on list_all_product_types (ALL): The user must be authenticated before product type information is provided.
# [conversation/verified] The user must be authenticated first by locating their user id via email or via name + zip code (ctx.verified_user_id must be set). If not authenticated, authenticate the user before listing product types.
def list_all_product_types_user_authenticated(args, data, ctx): return bool(ctx.verified_user_id)

# ---- rule list_all_product_types_within_user_scope on list_all_product_types (ALL): Product information may only be provided as part of helping the authenticated user.
# [llm/llm] The request must be for information about products related to the authenticated user's needs. Requests for tasks outside the policy scope must be denied or transferred.

# ---- rule modify_pending_order_address_authenticated_user on modify_pending_order_address (ALL): The user must be authenticated by email or name plus zip code before the address change.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id must be set) before this tool is called. If not, authenticate the user first by email or by name plus zip code.
def modify_pending_order_address_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_address_own_order_only on modify_pending_order_address (ALL): The order must belong to the authenticated user, and the agent must serve only that user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must match the verified user id (checked via get_order_details). If not, deny the request.
def modify_pending_order_address_order_owned_by_verified_user(args, data, ctx):
    order = data["order"]
    if order is None:
        return True
    return order["user_id"] == ctx.verified_user_id

# ---- rule modify_pending_order_address_status_pending on modify_pending_order_address (ALL): The order must be pending to modify its shipping address.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked via get_order_details). If it is not pending, deny the address change.
def modify_pending_order_address_order_status_pending(args, data, ctx):
    order = data["order"]
    if order is None:
        return True
    return order["status"] == "pending"

# ---- rule modify_pending_order_address_explicit_confirmation on modify_pending_order_address (ALL): The agent must list the address change details and obtain explicit user confirmation before updating the database.
# [conversation/verified] The user must explicitly reply 'yes' to the address change described by the agent, and that message must mention the order id.
def modify_pending_order_address_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args["order_id"])

# [llm/llm] Before asking for confirmation, the agent must explain the new shipping address and the order it applies to.

# ---- rule modify_pending_order_address_no_invented_address on modify_pending_order_address (ALL): The new address fields must come from the user, not be invented by the agent.
# [conversation/verified] The address1, city, state, country, and zip values must be provided or confirmed by the user. Do not make up any address information.
def modify_pending_order_address_address_from_user(args, data, ctx):
    return ctx.user_mentioned(args["address1"], args["city"], args["state"], args["country"], args["zip"])

# ---- rule modify_pending_order_items_authentication on modify_pending_order_items (ALL): The user must be authenticated before this tool is called.
# [conversation/verified] The user must be authenticated by user id lookup via email or name plus zip code before modifying items. If not, authenticate the user first.
def modify_pending_order_items_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_items_own_order_only on modify_pending_order_items (ALL): The order must belong to the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the authenticated user id. Deny the request if the order belongs to another user.
def modify_pending_order_items_order_owned_by_verified_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    if ctx.verified_user_id is None:
        return False
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_items_status_pending on modify_pending_order_items (ALL): The order must be pending.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (check it with get_order_details before acting).
def modify_pending_order_items_order_status_is_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_items_only_once on modify_pending_order_items (ALL): Items can be modified only once per order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] This order must not already have had its items modified with modify_pending_order_items. If it has, the action cannot be taken again.
def modify_pending_order_items_not_already_modified(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    if order['status'] == 'pending (item modified)':
        return False
    return ctx.times_executed('modify_pending_order_items', order_id=args['order_id']) == 0

# ---- rule modify_pending_order_items_same_product_available_items on modify_pending_order_items (ALL): Each item must be replaced by an available item of the same product type but different options.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch products = get_product_details({'product_id': "item['product_id']"}) for item in data['order']['items'] if data['order'] is not None else []
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] Each new item id must be of the same product type as the item it replaces, at the same list position, and must have a different option. Product type changes are not allowed.
def modify_pending_order_items_new_items_same_product(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    prods = data['products']
    items = order['items']
    old_ids = args['item_ids']
    new_ids = args['new_item_ids']
    if len(old_ids) != len(new_ids):
        return False
    for i in range(len(old_ids)):
        old_id = old_ids[i]
        new_id = new_ids[i]
        found = False
        for k in range(len(items)):
            if items[k]['item_id'] == old_id:
                found = True
                prod = prods[k]
                if prod is None:
                    return True
                if new_id not in prod['variants']:
                    return False
                if prod['variants'][new_id]['options'] == items[k]['options']:
                    return False
        if not found:
            return False
    return True

# [data/verified] Each new item must be available in inventory (check with get_item_details).
def modify_pending_order_items_new_items_available(args, data, ctx):
    recs = data['new_items']
    for r in recs:
        if r is not None and not r['available']:
            return False
    return True

# ---- rule modify_pending_order_items_payment_for_difference on modify_pending_order_items (ALL): A payment method must be provided to cover or receive the price difference.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The user must provide a payment method to pay or receive the refund of the price difference. Ask for it if missing.
def modify_pending_order_items_payment_method_provided(args, data, ctx):
    return bool(args['payment_method_id']) and ctx.user_mentioned(args['payment_method_id'])

# [data/unverified] If the chosen payment method is a gift card, its balance must cover the price difference.
def modify_pending_order_items_gift_card_balance_sufficient(args, data, ctx):
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    pm = user['payment_methods']
    pid = args['payment_method_id']
    if pid not in pm:
        return True
    method = pm[pid]
    if method['source'] != 'gift_card':
        return True
    old_total = 0
    for oid in args['item_ids']:
        for it in order['items']:
            if it['item_id'] == oid:
                old_total += it['price']
    new_total = 0
    for r in data['new_items']:
        if r is None:
            return True
        new_total += r['price']
    diff = new_total - old_total
    return method['balance'] >= diff

# ---- rule modify_pending_order_items_explicit_confirmation on modify_pending_order_items (ALL): The user must explicitly confirm the action details before the database is updated.
# [conversation/verified] The user must explicitly reply 'yes' to the listed modification details, and those details must mention the order id.
def modify_pending_order_items_user_explicit_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule modify_pending_order_items_complete_item_list on modify_pending_order_items (ALL): All items to be modified must be collected before the call, and the user must confirm the list is complete.
# [llm/llm] Before calling the tool, collect all items the user wants to modify into one list and remind the user to confirm they have provided every item they want changed, since this action can only be done once.

# ---- rule modify_pending_order_payment_rule_authenticated on modify_pending_order_payment (ALL): The user must be authenticated before the payment method of an order is modified.
# [conversation/verified] The user must first be authenticated by locating their user id via email, or via name + zip code. If not, authenticate the user first.
def modify_pending_order_payment_cond_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_payment_rule_own_order_only on modify_pending_order_payment (ALL): Only orders belonging to the authenticated user may be modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the authenticated user id (checked from get_order_details against ctx.verified_user_id). If not, deny the request.
def modify_pending_order_payment_cond_order_owner(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_payment_rule_status_pending on modify_pending_order_payment (ALL): The order must be pending to modify its payment method.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked from get_order_details). If not, deny the modification.
def modify_pending_order_payment_cond_status_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_payment_rule_explicit_confirmation on modify_pending_order_payment (ALL): The user must explicitly confirm the payment modification before it is executed.
# [conversation/verified] The user must explicitly answer 'yes' to the modification details the agent described (order id and new payment method). Ask for explicit confirmation first.
def modify_pending_order_payment_cond_user_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['payment_method_id'])

# ---- rule modify_pending_order_payment_rule_different_single_payment on modify_pending_order_payment (ALL): The user may choose only a single payment method that differs from the order's original payment method.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The payment_method_id must differ from the order's original payment method (checked from get_order_details). If it is the same, ask the user for a different payment method.
def modify_pending_order_payment_cond_different_method(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    originals = [p['payment_method_id'] for p in order['payment_history'] if p['transaction_type'] == 'payment']
    return args['payment_method_id'] not in originals

# ---- rule modify_pending_order_payment_rule_gift_card_balance on modify_pending_order_payment (ANY): If the new payment method is a gift card, it must have enough balance to cover the order total.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The new payment method is not a gift card (payment_method_id does not refer to a gift card).
def modify_pending_order_payment_cond_not_gift_card(args, data, ctx):
    return not args['payment_method_id'].startswith('gift_card')

# [data/verified] The gift card's balance (checked from get_user_details) must be at least the order total (checked from get_order_details). If not, ask the user for a different payment method.
def modify_pending_order_payment_cond_gift_card_covers_total(args, data, ctx):
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    card = user['payment_methods'].get(args['payment_method_id'])
    if card is None or card['source'] != 'gift_card':
        return True
    total = sum([i['price'] for i in order['items']])
    return card['balance'] >= total

# ---- rule modify_user_address_authentication on modify_user_address (ALL): The user must be authenticated before the default address can be changed.
# [conversation/verified] The user must be authenticated by email or by name plus zip code first (ctx.verified_user_id must be set). Even if the user gives a user id, authenticate first.
def modify_user_address_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_user_address_own_user_only on modify_user_address (ALL): The user_id used in the call must be the authenticated user's own id, not any other user's.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] The user_id argument must equal the verified user id (ctx.verified_user_id). If the request concerns another user, deny it.
def modify_user_address_user_id_matches_verified(args, data, ctx):
    return args.get('user_id') is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule modify_user_address_default_address_scope on modify_user_address (ALL): The request must be to change the user's own default address, which is an allowed task.
# [llm/llm] The user must be asking to modify their default user address. Requests for other tasks or other users' addresses must be denied.

# ---- rule modify_user_address_details_listed_and_confirmed on modify_user_address (ALL): The agent must list the address change details and obtain explicit yes confirmation before updating the database.
# [llm/llm] Before asking for confirmation, the agent must list the full new address details (address1, address2, city, state, country, zip) to the user.

# [conversation/verified] The user's latest message must be an explicit yes to the address change the agent just described.
def modify_user_address_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The yes confirmation must refer to the new address values (address1, city, state, zip) that the agent listed.
def modify_user_address_confirmation_mentions_new_address(args, data, ctx):
    return ctx.confirmation_mentions(args['address1'], args['city'], args['state'], args['zip'])

# ---- rule modify_user_address_values_from_user on modify_user_address (ALL): The new address values must come from the user or tools, not be invented by the agent.
# [conversation/verified] The new address line, city, state and zip used in the call must have been provided by the user (ctx.user_mentioned). Do not make up address information; ask the user for missing details.
def modify_user_address_new_address_mentioned_by_user(args, data, ctx):
    return ctx.user_mentioned(args['address1'], args['city'], args['state'], args['zip'])

# ---- rule return_delivered_order_items_authenticated on return_delivered_order_items (ALL): The user must be authenticated (ctx.verified_user_id is set) before the return is made. If not, authenticate first by email or by name and zip code.
# [conversation/verified] The user identity must be authenticated via find_user_id_by_email or find_user_id_by_name_zip before returning items (ctx.verified_user_id must be set).
def return_delivered_order_items_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule return_delivered_order_items_own_order on return_delivered_order_items (ALL): The order must belong to the authenticated user. Requests for another user's order must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked from get_order_details against ctx.verified_user_id). Otherwise deny the request.
def return_delivered_order_items_order_owned_by_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule return_delivered_order_items_status_delivered on return_delivered_order_items (ALL): The order status must be 'delivered' before items can be returned (check with get_order_details).
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (it is checked from get_order_details). If it is not, the return cannot be made.
def return_delivered_order_items_order_is_delivered(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'delivered'

# ---- rule return_delivered_order_items_explicit_confirmation on return_delivered_order_items (ALL): The user must explicitly confirm with 'yes' the order id and the list of items to be returned, after the agent lists the return details.
# [conversation/verified] The agent must list the return details (order id and items) and the user must answer 'yes' to that exact action (ctx.confirmation_mentions must cover the order id and item ids).
def return_delivered_order_items_user_confirmed_order_and_items(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id']) and all([ctx.confirmation_mentions(x) for x in args['item_ids']])

# ---- rule return_delivered_order_items_payment_provided on return_delivered_order_items (ALL): The user must provide the payment method that will receive the refund.
# [conversation/verified] The user must have provided the payment method id that will receive the refund; ask the user for it if not provided.
def return_delivered_order_items_user_provided_payment_method(args, data, ctx):
    return bool(args.get('payment_method_id')) and ctx.user_mentioned(args['payment_method_id'])

# ---- rule return_delivered_order_items_refund_destination on return_delivered_order_items (ANY): The refund payment method must be either the order's original payment method or an existing gift card of the user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_method_id must equal the original payment method of the order (checked from get_order_details).
def return_delivered_order_items_payment_is_original(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return any([p['payment_method_id'] == args['payment_method_id'] for p in order['payment_history'] if p['transaction_type'] == 'payment'])

# [data/verified] The payment_method_id must be an existing gift card in the user's profile (checked from get_user_details).
def return_delivered_order_items_payment_is_existing_gift_card(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    pm = user['payment_methods'].get(args['payment_method_id'])
    return pm is not None and pm['source'] == 'gift_card'

# ---- rule transfer_to_human_agents_authenticated_first on transfer_to_human_agents (ALL): The user must be authenticated (ctx.verified_user_id must be set via find_user_id_by_email or find_user_id_by_name_zip) before transferring to a human agent. If not, authenticate the user first.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id is not None) before the transfer. If not, authenticate by email or name plus zip code first.
def transfer_to_human_agents_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule transfer_to_human_agents_only_when_requested_or_out_of_scope on transfer_to_human_agents (ANY): Transfer to a human agent only if the user explicitly asks for a human agent or the request cannot be handled within the agent's scope and tools.
# [llm/llm] The user has explicitly asked for a human agent in the conversation.

# [llm/llm] The user's request cannot be solved with the available tools and the policy's scope of actions (cancel/modify/return/exchange pending or delivered orders, modify default address, provide information about own profile, orders and products).

# ---- rule transfer_to_human_agents_not_a_policy_violation on transfer_to_human_agents (ALL): Do not transfer for requests that are against the policy; deny them instead. Also do not transfer for requests about other users; deny them.
# [llm/llm] The request must not be against the policy (for example a request about another user's records or a disallowed cancellation reason). Such requests must be denied rather than transferred.
