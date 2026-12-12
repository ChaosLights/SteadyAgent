"""Checks compiled automatically from the retail policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule calculate_user_authenticated on calculate (ALL): The user must be authenticated before any calculation is performed for them. If the user is not yet authenticated, first authenticate them by email or by name and zip code.
# [conversation/verified] The user identity must be established (ctx.verified_user_id is set) by locating the user id via email, or via name and zip code, before calling calculate.
def calculate_user_authenticated_verified_user(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule cancel_pending_order_authenticated_user on cancel_pending_order (ALL): The user must be authenticated (user id located via email or name + zip code) before the order can be cancelled.
# [conversation/verified] ctx.verified_user_id must be set. If the user is not authenticated, first authenticate them via find_user_id_by_email or find_user_id_by_name_zip.
def cancel_pending_order_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule cancel_pending_order_own_order_only on cancel_pending_order (ALL): Only the authenticated user's own order may be cancelled; requests about other users must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked via get_order_details). If it belongs to another user, deny the request.
def cancel_pending_order_order_belongs_to_user(args, data, ctx):
    rec = data['order']
    if rec is None:
        return True
    return rec['user_id'] == ctx.verified_user_id

# ---- rule cancel_pending_order_status_pending on cancel_pending_order (ALL): The order can only be cancelled if its status is 'pending'.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked via get_order_details before cancelling). If it is 'processed', 'delivered', or 'cancelled', do not cancel.
def cancel_pending_order_status_is_pending(args, data, ctx):
    rec = data['order']
    if rec is None:
        return True
    return rec['status'] == 'pending'

# ---- rule cancel_pending_order_reason_allowed on cancel_pending_order (ANY): The cancellation reason must be either 'no longer needed' or 'ordered by mistake'.
# [data/verified] The reason argument equals 'no longer needed'.
def cancel_pending_order_reason_no_longer_needed(args, data, ctx):
    return args.get('reason') == 'no longer needed'

# [data/verified] The reason argument equals 'ordered by mistake'.
def cancel_pending_order_reason_ordered_by_mistake(args, data, ctx):
    return args.get('reason') == 'ordered by mistake'

# ---- rule cancel_pending_order_order_id_grounded on cancel_pending_order (ALL): The order id must come from what the user provided or from records looked up in this conversation, not invented.
# [conversation/verified] ctx.user_mentioned(order_id) must hold; the order id must be grounded in the user's message or an agent-listed order.
def cancel_pending_order_order_id_mentioned(args, data, ctx):
    return ctx.user_mentioned(args['order_id'])

# ---- rule cancel_pending_order_explicit_confirmation on cancel_pending_order (ALL): The agent must list the cancellation details (order id and reason) and obtain an explicit 'yes' from the user before cancelling.
# [conversation/verified] The latest user message must be an explicit 'yes' to the cancellation details the agent just listed.
def cancel_pending_order_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The agent's message the user said yes to must mention both the order id and the cancellation reason.
def cancel_pending_order_confirmation_mentions_order_and_reason(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['reason'])

# ---- rule exchange_delivered_order_items_user_authenticated on exchange_delivered_order_items (ALL): The user must be authenticated before any exchange is made.
# [conversation/verified] The user identity must be authenticated first by locating the user id via email, or via name + zip code, even if the user already provided the user id.
def exchange_delivered_order_items_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule exchange_delivered_order_items_own_order_only on exchange_delivered_order_items (ALL): The exchange may only be done on an order that belongs to the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order_id must belong to the verified user id (check with get_order_details or get_user_details). If it belongs to another user, deny the request.
def exchange_delivered_order_items_order_belongs_to_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order.get('user_id') == ctx.verified_user_id

# ---- rule exchange_delivered_order_items_order_delivered on exchange_delivered_order_items (ALL): Only delivered orders can be exchanged.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (checked from get_order_details). Otherwise the exchange cannot be made.
def exchange_delivered_order_items_status_delivered(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order.get('status') == 'delivered'

# ---- rule exchange_delivered_order_items_once_per_order on exchange_delivered_order_items (ALL): An order can only be exchanged once.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] No exchange has already been executed for this order in this conversation or recorded on the order. If one has, deny the request.
def exchange_delivered_order_items_not_already_exchanged(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    if order.get('exchange_items') is not None:
        return False
    return ctx.times_executed('exchange_delivered_order_items', order_id=args['order_id']) == 0

# ---- rule exchange_delivered_order_items_items_valid on exchange_delivered_order_items (ALL): Each item to exchange must belong to the order and be swapped for an available item of the same product but a different option.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch products = get_product_details({'product_id': "item['product_id']"}) for item in data['order']['items']
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] Every id in item_ids must be an item of the given order (check with get_order_details).
def exchange_delivered_order_items_item_ids_in_order(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    for oid in args['item_ids']:
        found = False
        for it in order['items']:
            if it['item_id'] == oid:
                found = True
        if not found:
            return False
    return True

# [data/verified] Every id in new_item_ids must be an available variant item (check with get_item_details).
def exchange_delivered_order_items_new_items_available(args, data, ctx):
    for nd in data['new_items']:
        if nd is not None and not nd['available']:
            return False
    return True

# [data/verified] Each new item id must be the same product as the item it replaces, at the same list position, and must have a different option. Product type changes are not allowed.
def exchange_delivered_order_items_same_product_type(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    if len(args['new_item_ids']) != len(args['item_ids']):
        return False
    products = data['products']
    new_items = data['new_items']
    old_items = order['items']
    for i in range(len(args['item_ids'])):
        old_id = args['item_ids'][i]
        j = -1
        for k in range(len(old_items)):
            if old_items[k]['item_id'] == old_id:
                j = k
        if j < 0:
            continue
        prod = products[j]
        nd = new_items[i]
        if prod is None or nd is None:
            continue
        if args['new_item_ids'][i] not in prod['variants']:
            return False
        if nd['options'] == old_items[j]['options']:
            return False
    return True

# ---- rule exchange_delivered_order_items_payment_method_valid on exchange_delivered_order_items (ALL): A payment method must be provided to pay or receive the price difference.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [conversation/verified] The user must have provided the payment method to use for the price difference.
def exchange_delivered_order_items_payment_method_provided_by_user(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# [data/verified] If the payment method is a gift card, its balance must cover the price difference. Check it from get_user_details.
def exchange_delivered_order_items_gift_card_balance_sufficient(args, data, ctx):
    pm = args['payment_method_id']
    if not pm.startswith('gift_card'):
        return True
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    card = user['payment_methods'].get(pm)
    if card is None:
        return True
    old = 0.0
    for oid in args['item_ids']:
        for it in order['items']:
            if it['item_id'] == oid:
                old += it['price']
    new = 0.0
    for nd in data['new_items']:
        if nd is not None:
            new += nd['price']
    return card['balance'] >= new - old

# ---- rule exchange_delivered_order_items_explicit_confirmation on exchange_delivered_order_items (ALL): The agent must list the exchange details and get explicit user confirmation before updating the database.
# [conversation/verified] The user must explicitly reply 'yes' to the exchange details the agent listed right before the call.
def exchange_delivered_order_items_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The confirmed agent message must mention the order_id being exchanged.
def exchange_delivered_order_items_confirmation_mentions_order(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule exchange_delivered_order_items_all_items_collected on exchange_delivered_order_items (ALL): All items to be exchanged must be collected before the call, since the exchange can only be done once.
# [llm/llm] Before the call, remind the customer to confirm they have provided all items they want to exchange, and include the full list in item_ids and new_item_ids.

# ---- rule find_user_id_by_name_zip_authenticate_first on find_user_id_by_name_zip (ANY): Authentication must happen at the start of the conversation by locating the user id via email or via name plus zip code. Name plus zip may only be used if the user was not found by email or cannot remember their email.
# [data/verified] find_user_id_by_email must already have been executed in this conversation and must have failed to find the user (check ctx.times_executed('find_user_id_by_email') and the result).
def find_user_id_by_name_zip_email_lookup_failed(args, data, ctx):
    return ctx.times_executed('find_user_id_by_email') > 0

# [conversation/unverified] The user must state that they cannot remember their email address before name plus zip can be used for authentication.
def find_user_id_by_name_zip_user_cannot_recall_email(args, data, ctx):
    return False

# ---- rule find_user_id_by_name_zip_user_provided_arguments on find_user_id_by_name_zip (ALL): The first name, last name and zip code must be provided by the user and must not be invented by the agent.
# [conversation/verified] The first name, last name and zip code must all be stated by the user (ctx.user_mentioned(first_name, last_name, zip) must hold). Ask the user for any missing value.
def find_user_id_by_name_zip_args_grounded(args, data, ctx):
    return ctx.user_mentioned(args['first_name'], args['last_name'], args['zip'])

# ---- rule find_user_id_by_name_zip_single_user_only on find_user_id_by_name_zip (ANY): The agent can only help one user per conversation. If a user is already authenticated, a new lookup must not be used to serve a different user.
#   fetch verified_user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] No user has been authenticated yet in this conversation (ctx.verified_user_id is None).
def find_user_id_by_name_zip_no_prior_user(args, data, ctx):
    return ctx.verified_user_id is None

# [data/verified] If a user is already authenticated, the name and zip provided must belong to that same verified user id; otherwise deny the request.
def find_user_id_by_name_zip_matches_verified_user(args, data, ctx):
    user = data['verified_user']
    if user is None:
        return True
    name = user['name']
    return name['first_name'].strip().lower() == args['first_name'].strip().lower() and name['last_name'].strip().lower() == args['last_name'].strip().lower() and user['address']['zip'].strip() == args['zip'].strip()

# ---- rule find_user_id_by_name_zip_one_tool_call_at_a_time on find_user_id_by_name_zip (ALL): Only one tool call may be made at a time, and the agent must not respond to the user in the same turn as a tool call.
# [llm/llm] Make this lookup as the only tool call in this turn and do not send a user-facing message in the same turn.

# ---- rule find_user_id_by_email_authenticate_first on find_user_id_by_email (ALL): Authenticate the user by locating their user id via email. The email used must be one the user actually provided in this conversation, never invented.
# [conversation/verified] The email passed to the lookup must be grounded in what the user provided in this conversation. If the user has not given an email, ask for it instead of making one up.
def find_user_id_by_email_email_provided_by_user(args, data, ctx): return ctx.user_mentioned(args['email'])

# ---- rule find_user_id_by_email_serve_only_one_user on find_user_id_by_email (ANY): Only one user can be helped per conversation. The lookup is allowed only if no user is verified yet, or if the email belongs to the already verified user.
#   fetch lookup = find_user_id_by_email({'email': "args['email']"})
# [conversation/verified] No user has been authenticated yet in this conversation (ctx.verified_user_id is None).
def find_user_id_by_email_no_user_verified_yet(args, data, ctx): return ctx.verified_user_id is None

# [data/verified] The user id found for this email must equal the already verified user id (ctx.verified_user_id). Otherwise deny the request, since it concerns another user.
def find_user_id_by_email_matches_verified_user(args, data, ctx): return data['lookup'] is None or ctx.verified_user_id is None or data['lookup'] == ctx.verified_user_id

# ---- rule get_order_details_user_authenticated on get_order_details (ALL): The user must be authenticated before looking up any order.
# [conversation/verified] The user must be authenticated first, by email or by name plus zip code, even if they already provided a user id (ctx.verified_user_id must be set). If not, ask for their email or name and zip code and authenticate them first.
def get_order_details_user_authenticated_cond(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_order_details_order_belongs_to_verified_user on get_order_details (ALL): The order must belong to the authenticated user; requests about other users' orders must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the authenticated user id (ctx.verified_user_id). If it belongs to another user, deny the request and do not share its details.
def get_order_details_order_owner_matches_user_cond(args, data, ctx): order = data['order']; return True if order is None else order['user_id'] == ctx.verified_user_id

# ---- rule get_order_details_order_id_grounded on get_order_details (ALL): The order id must come from the user or from records retrieved in this conversation, not be invented.
# [conversation/verified] The order_id must be mentioned by the user or obtained from a tool output in this conversation (ctx.user_mentioned(order_id)). Do not make up order ids; ask the user for the order id if it is unknown.
def get_order_details_order_id_grounded_cond(args, data, ctx): return ctx.user_mentioned(args['order_id'])

# ---- rule get_product_details_rule_authenticated on get_product_details (ALL): The user must be authenticated before any product information is looked up.
# [conversation/verified] The user must first be authenticated by locating their user id via email, or via name + zip code. If not yet authenticated, ask for the email or name + zip code and authenticate before looking up product details.
def get_product_details_cond_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_product_details_rule_product_info_scope on get_product_details (ALL): Product lookups are allowed only as product information support for an authenticated user.
# [llm/llm] The request must be for information about related products, not for a task outside the agent's scope. Otherwise deny the request or transfer it if it cannot be handled within scope.

# ---- rule get_product_details_rule_product_id_grounded on get_product_details (ALL): The product id must come from the user or from tool outputs, never be invented.
# [conversation/verified] The product_id must be provided by the user or taken from a prior tool output. Do not make up a product id; ask the user for it or look it up first.
def get_product_details_cond_product_id_grounded(args, data, ctx): return ctx.user_mentioned(args.get('product_id'))

# ---- rule get_item_details_authenticated_user on get_item_details (ALL): The user must be authenticated before item details are looked up.
# [conversation/verified] The user identity must be authenticated first, by email or by name plus zip code, before calling get_item_details. If not authenticated, ask for email or name and zip code.
def get_item_details_user_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_item_details_scope_single_user on get_item_details (ALL): Item lookups must serve only the authenticated user and must not serve any other user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch user_orders = get_order_details({'order_id': 'o'}) for item in data['user']['orders']
# [conversation/unverified] The request must relate only to the authenticated user's own records or information. Deny requests for tasks related to any other user.
def get_item_details_request_for_verified_user_only(args, data, ctx): return ctx.verified_user_id is not None and (data.get('user_orders') is None or args.get('item_id') in [it.get('item_id') for o in data.get('user_orders') if o is not None for it in o.get('items', [])])

# ---- rule get_item_details_grounded_item_id on get_item_details (ALL): The item id must come from the user or from records retrieved in this conversation, never invented.
# [conversation/verified] The item_id must be provided by the user or obtained from a tool output in this conversation (such as order details). Do not make up item ids.
def get_item_details_item_id_grounded(args, data, ctx): return ctx.user_mentioned(args['item_id'])

# ---- rule get_item_details_within_scope on get_item_details (ALL): Item information may only be provided as part of the agent's supported scope.
# [llm/llm] The lookup must support a request to look up information about the user's orders or related products. If the request is outside the agent's scope, deny it or transfer to a human agent.

# ---- rule get_user_details_rule_authenticated_first on get_user_details (ALL): The user must be authenticated before user details are looked up, by locating their user id via email or via name plus zip code, even if the user already provided the user id.
# [conversation/verified] The user identity must be verified through find_user_id_by_email or find_user_id_by_name_zip before calling get_user_details (ctx.verified_user_id must be set). If not, authenticate the user first by email or name plus zip code.
def get_user_details_cond_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_user_details_rule_own_user_only on get_user_details (ALL): Only the authenticated user's own details and orders may be looked up; requests about any other user must be denied.
# [conversation/verified] The user_id argument must equal the verified user id (ctx.verified_user_id). Do not look up any other user's details.
def get_user_details_cond_matches_verified_user(args, data, ctx): return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule list_all_product_types_authenticated_user on list_all_product_types (ALL): The user must be authenticated (user id located via email or name + zip code) before listing product types.
# [conversation/verified] The user must be authenticated first. Ask for the email, or the first name, last name and zip code, and locate the user id before listing product types.
def list_all_product_types_user_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule list_all_product_types_in_scope on list_all_product_types (ALL): Product type lookups must be for providing product information within the agent's scope.
# [llm/llm] The user's request must be for information about related products, which is within the agent's scope. Deny requests that fall outside the policy.

# ---- rule modify_pending_order_address_user_authenticated on modify_pending_order_address (ALL): The user must be authenticated before any order address change.
# [conversation/verified] The user must first be authenticated by locating their user id via email, or via name + zip code (ctx.verified_user_id must be set). If not, authenticate the user before proceeding.
def modify_pending_order_address_user_authenticated_cond(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule modify_pending_order_address_order_belongs_to_user on modify_pending_order_address (ALL): The order must belong to the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The user id on the order (from get_order_details) must match the verified user id. If the order belongs to another user, deny the request.
def modify_pending_order_address_order_belongs_to_user_cond(args, data, ctx): return data['order'] is None or (ctx.verified_user_id is not None and data['order']['user_id'] == ctx.verified_user_id)

# ---- rule modify_pending_order_address_status_pending on modify_pending_order_address (ALL): The order must be in pending status to modify its shipping address.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked via get_order_details) before calling the tool. If it is not pending, deny the address change.
def modify_pending_order_address_status_pending_cond(args, data, ctx): return data['order'] is None or data['order']['status'] == 'pending'

# ---- rule modify_pending_order_address_explicit_confirmation on modify_pending_order_address (ALL): The user must explicitly confirm the address change before it is made.
# [conversation/verified] Before the update, list the action details (order id and new address) and obtain an explicit 'yes' from the user that mentions the order id.
def modify_pending_order_address_explicit_confirmation_cond(args, data, ctx): return ctx.confirmation_mentions(args['order_id'])

# ---- rule modify_pending_order_address_grounded_address on modify_pending_order_address (ALL): The new address must come from the user or tools, not be invented.
# [conversation/verified] The address values (address1, city, state, country, zip) must be provided by the user or come from tool outputs; do not make up any address information.
def modify_pending_order_address_grounded_address_cond(args, data, ctx): vals = [args['address1'], args['city'], args['state'], args['country'], args['zip']]; vals = vals + ([args['address2']] if args.get('address2') else []); return ctx.user_mentioned(*vals)

# ---- rule modify_pending_order_items_authentication on modify_pending_order_items (ALL): The user must be authenticated before this action can be taken.
# [conversation/verified] The user identity must already be authenticated by email or name plus zip code; ctx.verified_user_id must be set before modifying items.
def modify_pending_order_items_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_items_own_order on modify_pending_order_items (ALL): The order must belong to the authenticated user and no other user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the authenticated user id (ctx.verified_user_id), checked via get_order_details. If not, deny the request.
def modify_pending_order_items_order_owned_by_user(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_items_status_pending on modify_pending_order_items (ALL): The order must be pending.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending', checked via get_order_details before the action.
def modify_pending_order_items_order_status_pending(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_items_only_once on modify_pending_order_items (ALL): Items can be modified only once per order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] modify_pending_order_items must not have already been executed successfully for this order id (ctx.times_executed must be 0).
def modify_pending_order_items_not_previously_executed(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    if order['status'] == 'pending (items modifed)':
        return False
    return ctx.times_executed('modify_pending_order_items', order_id=args['order_id']) == 0

# ---- rule modify_pending_order_items_grounded_ids on modify_pending_order_items (ALL): Order, item and payment identifiers must come from the user or from records, never invented.
# [conversation/verified] The order id must be provided by the user or come from a record looked up in this conversation.
def modify_pending_order_items_order_id_grounded(args, data, ctx):
    return ctx.user_mentioned(args['order_id'])

# [conversation/verified] The item ids to modify and the new item ids must be ones the user chose or that appear in records looked up in this conversation.
def modify_pending_order_items_item_ids_grounded(args, data, ctx):
    return ctx.user_mentioned(*args['item_ids']) and ctx.user_mentioned(*args['new_item_ids'])

# ---- rule modify_pending_order_items_explicit_confirmation on modify_pending_order_items (ALL): The user must explicitly confirm the listed action details before the database is updated.
# [conversation/verified] The user must have replied explicit yes to the agent's listed exchange details that mention the order id (ctx.confirmation_mentions(order_id)).
def modify_pending_order_items_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule modify_pending_order_items_complete_list on modify_pending_order_items (ALL): The full list of items to change must be collected and confirmed before the call.
# [llm/llm] Before calling, remind the customer to confirm they have provided all the items they want to modify, and collect every item into the lists.

# ---- rule modify_pending_order_items_item_validity on modify_pending_order_items (ALL): Each modified item must be part of the order and replaced by a valid new item.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch products = get_product_details({'product_id': "item['product_id']"}) for item in data['order']['items'] if data['order'] else []
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] Each entry of item_ids must be an item in the order's items, checked via get_order_details.
def modify_pending_order_items_item_in_order(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    ids = [i['item_id'] for i in order['items']]
    return all(x in ids for x in args['item_ids'])

# [data/verified] Each entry of new_item_ids must be an available variant item, checked via get_item_details.
def modify_pending_order_items_new_item_available(args, data, ctx):
    recs = data.get('new_items')
    if recs is None:
        return True
    return all(r is None or r['available'] for r in recs)

# [data/verified] Each new item must be the same product as the original item at the same list position; product type changes are not allowed.
def modify_pending_order_items_same_product(args, data, ctx):
    order = data.get('order')
    prods = data.get('products')
    if order is None or prods is None:
        return True
    for i in range(len(args['item_ids'])):
        if i >= len(args['new_item_ids']):
            return False
        j = -1
        for k in range(len(order['items'])):
            if order['items'][k]['item_id'] == args['item_ids'][i]:
                j = k
                break
        if j < 0 or j >= len(prods):
            continue
        prod = prods[j]
        if prod is None:
            continue
        if args['new_item_ids'][i] not in prod['variants']:
            return False
    return True

# [data/verified] Each new item must have a different product option from the original item at the same list position.
def modify_pending_order_items_different_option(args, data, ctx):
    order = data.get('order')
    news = data.get('new_items')
    if order is None or news is None:
        return True
    for i in range(len(args['item_ids'])):
        if i >= len(args['new_item_ids']) or i >= len(news):
            continue
        orig = None
        for k in range(len(order['items'])):
            if order['items'][k]['item_id'] == args['item_ids'][i]:
                orig = order['items'][k]
                break
        if orig is None or news[i] is None:
            continue
        if news[i]['options'] == orig['options']:
            return False
    return True

# [data/verified] item_ids and new_item_ids must have the same length, with new_item_ids aligned position by position to item_ids.
def modify_pending_order_items_paired_lists(args, data, ctx):
    return len(args['item_ids']) == len(args['new_item_ids'])

# ---- rule modify_pending_order_items_payment on modify_pending_order_items (ALL): A payment method must be provided to pay or receive the price difference.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [conversation/verified] The user must have provided the payment method id to pay or receive the refund of the price difference.
def modify_pending_order_items_payment_method_provided(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# [data/verified] The payment method id must belong to the authenticated user's profile, checked via get_user_details.
def modify_pending_order_items_payment_method_owned(args, data, ctx):
    user = data.get('user')
    if user is None:
        return True
    return args['payment_method_id'] in user['payment_methods']

# [data/verified] If the payment method is a gift card, its balance must cover the price difference.
def modify_pending_order_items_gift_card_balance(args, data, ctx):
    user = data.get('user')
    order = data.get('order')
    news = data.get('new_items')
    if user is None or order is None or news is None:
        return True
    method = user['payment_methods'].get(args['payment_method_id'])
    if method is None or method['source'] != 'gift_card':
        return True
    if any(r is None for r in news):
        return True
    orig_total = 0.0
    for iid in args['item_ids']:
        for it in order['items']:
            if it['item_id'] == iid:
                orig_total += it['price']
                break
    new_total = sum(r['price'] for r in news)
    return method['balance'] >= new_total - orig_total

# ---- rule modify_pending_order_payment_authenticated_user on modify_pending_order_payment (ALL): The user must be authenticated before the payment method of an order is modified.
# [conversation/verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before proceeding.
def modify_pending_order_payment_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_payment_own_order_only on modify_pending_order_payment (ALL): The order must belong to the authenticated user; requests about other users' orders must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked from get_order_details against ctx.verified_user_id). If not, deny the request.
def modify_pending_order_payment_order_owner_matches(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_payment_status_pending on modify_pending_order_payment (ALL): The order must be pending before its payment method can be modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (check it with get_order_details before the call). If it is not pending, deny the modification.
def modify_pending_order_payment_status_is_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_payment_new_method_rules on modify_pending_order_payment (ALL): The new payment method must be a single method from the user's profile that differs from the original payment method.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_method_id must differ from the order's original payment method (check get_order_details). If it is the same, ask the user to choose a different payment method.
def modify_pending_order_payment_method_different_from_original(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    pm = args['payment_method_id']
    for p in order['payment_history']:
        if p['transaction_type'] == 'payment' and p['payment_method_id'] == pm:
            return False
    return True

# [data/verified] The payment_method_id must be a payment method listed in the user's profile (check get_user_details). If it is not, ask the user to choose one of their existing payment methods.
def modify_pending_order_payment_method_belongs_to_user(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['payment_method_id'] in user['payment_methods']

# ---- rule modify_pending_order_payment_gift_card_balance on modify_pending_order_payment (ALL): If the new payment method is a gift card, it must cover the order total.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] If payment_method_id is a gift card, its balance must be enough to cover the order's total amount (check get_user_details or get_order_details). If not, deny the gift card option and let the user choose another method.
def modify_pending_order_payment_gift_card_covers_total(args, data, ctx):
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    method = user['payment_methods'].get(args['payment_method_id'])
    if method is None or method['source'] != 'gift_card':
        return True
    total = 0
    for item in order['items']:
        total += item['price']
    return method['balance'] >= total

# ---- rule modify_pending_order_payment_explicit_confirmation on modify_pending_order_payment (ALL): The agent must list the change details and obtain explicit user confirmation before updating the database.
# [conversation/verified] The user must explicitly answer 'yes' to the agent's description of the payment change. The description must name the order id and the new payment method id.
def modify_pending_order_payment_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The confirmed agent message must mention both the order_id and the payment_method_id being used in the call.
def modify_pending_order_payment_confirmation_mentions_details(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['payment_method_id'])

# ---- rule modify_user_address_authentication on modify_user_address (ALL): The user must be authenticated before modifying the address
# [conversation/verified] The user must be authenticated first (ctx.verified_user_id must be set) by locating their user id via email, or via name + zip code, even if the user already provided the user id
def modify_user_address_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_user_address_own_user_only on modify_user_address (ALL): The address can only be modified for the authenticated user's own profile
# [conversation/verified] The user_id argument must equal the authenticated user id (ctx.verified_user_id); deny any request to modify the address of another user
def modify_user_address_user_id_matches_verified(args, data, ctx):
    return ctx.verified_user_id is not None and args["user_id"] == ctx.verified_user_id

# ---- rule modify_user_address_explicit_confirmation on modify_user_address (ALL): The user must explicitly confirm the address change before it is made
# [conversation/verified] The user must reply with an explicit 'yes' to the address change details the agent described
def modify_user_address_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed)

# [conversation/verified] The agent message the user confirmed must mention the address1, city, state, zip and country being set
def modify_user_address_confirmation_mentions_address(args, data, ctx):
    return ctx.confirmation_mentions(args["address1"], args["city"], args["state"], args["zip"], args["country"])

# ---- rule modify_user_address_grounded_values on modify_user_address (ALL): The new address values must come from the user, not be invented by the agent
# [conversation/verified] The address1, city, state, zip and country values must be provided by the user or grounded in records looked up in this conversation; do not make up address information
def modify_user_address_values_from_user(args, data, ctx):
    return ctx.user_mentioned(args["address1"], args["city"], args["state"], args["zip"], args["country"])

# ---- rule modify_user_address_list_details_before_action on modify_user_address (ALL): The agent must list the address modification details before calling the tool
# [llm/llm] Before calling the tool, the agent must explain the full new default address that will be set and ask the user for explicit yes/no confirmation

# ---- rule return_delivered_order_items_auth on return_delivered_order_items (ALL): The user must be authenticated before the return is processed.
# [conversation/verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set) before any return is made.
def return_delivered_order_items_auth_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule return_delivered_order_items_own_order on return_delivered_order_items (ALL): The order must belong to the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order_id must belong to the verified user id (checked from get_order_details). If it belongs to another user, deny the request.
def return_delivered_order_items_own_order_owner(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o.get('user_id') == ctx.verified_user_id

# ---- rule return_delivered_order_items_status_delivered on return_delivered_order_items (ALL): The order must be delivered to be returned.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (checked from get_order_details). Otherwise the return cannot be made.
def return_delivered_order_items_status_delivered_check(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o.get('status') == 'delivered'

# ---- rule return_delivered_order_items_items_in_order on return_delivered_order_items (ALL): Every item to be returned must be an item of this order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] Each item_id must appear among the items ordered in the order (checked from get_order_details).
def return_delivered_order_items_items_in_order_check(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    for iid in args['item_ids']:
        found = False
        for it in o.get('items', []):
            if it.get('item_id') == iid:
                found = True
        if not found:
            return False
    return True

# ---- rule return_delivered_order_items_explicit_confirmation on return_delivered_order_items (ALL): The user must explicitly confirm the return details before the tool is called.
# [conversation/verified] The user must explicitly reply 'yes' to the return details the agent listed right before the call.
def return_delivered_order_items_user_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The confirmed message must mention the order id and every item id being returned.
def return_delivered_order_items_confirmation_mentions_ids(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], *args['item_ids'])

# ---- rule return_delivered_order_items_payment_method_provided on return_delivered_order_items (ALL): The user must provide the payment method for the refund.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The payment_method_id must be one the user provided, or one shown in the user's or order's records (ctx.user_mentioned).
def return_delivered_order_items_payment_method_from_user(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# ---- rule return_delivered_order_items_refund_destination on return_delivered_order_items (ANY): The refund must go to an allowed payment method.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_method_id is the original payment method of the order.
def return_delivered_order_items_refund_original_method(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    for p in o.get('payment_history', []):
        if p.get('transaction_type') == 'payment' and p.get('payment_method_id') == args['payment_method_id']:
            return True
    return False

# [data/verified] The payment_method_id is an existing gift card in the user's profile.
def return_delivered_order_items_refund_existing_gift_card(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    pm = u.get('payment_methods', {})
    m = pm.get(args['payment_method_id'])
    if m is None:
        return False
    return m.get('source') == 'gift_card'

# ---- rule transfer_to_human_agents_authenticated_user on transfer_to_human_agents (ALL): The user must be authenticated before a transfer to a human agent.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id must be set) by locating their user id via email or name + zip code before transferring. If not authenticated, authenticate the user first.
def transfer_to_human_agents_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule transfer_to_human_agents_request_outside_scope on transfer_to_human_agents (ALL): The transfer is only allowed when the request cannot be handled within the agent's scope.
# [llm/llm] The user's request must be something that cannot be handled with the available tools and policy (cancel/modify/return/exchange orders, modify default address, or look up their own profile, orders, and products). If it can be handled, handle it instead of transferring.

# ---- rule transfer_to_human_agents_own_user_scope on transfer_to_human_agents (ALL): The transfer summary must concern only the authenticated user and their own records.
# [llm/llm] The issue being transferred must relate only to the authenticated user's own account and records; requests about any other user must be denied rather than transferred.
