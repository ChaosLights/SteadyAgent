"""Checks compiled automatically from the retail policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule calculate_requires_authentication on calculate (ALL): The user must be authenticated before any tool is used, including calculate. Authenticate first by locating the user id via email or via name + zip code.
# [conversation/verified] The user identity must be verified (ctx.verified_user_id is set) before calling calculate. If it is not, authenticate the user by email or by name + zip code first.
def calculate_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule cancel_pending_order_authenticated_user on cancel_pending_order (ALL): The user must be authenticated (user id located via email, or via name + zip code) before any cancellation.
# [conversation/verified] ctx.verified_user_id must be set. If it is not, authenticate the user first by email or by name + zip code.
def cancel_pending_order_user_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule cancel_pending_order_own_order_only on cancel_pending_order (ALL): The order to cancel must belong to the authenticated user; requests about any other user must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal ctx.verified_user_id (checked via get_order_details or get_user_details). If not, deny the request.
def cancel_pending_order_order_owned_by_verified_user(args, data, ctx): return data['order'] is None or data['order'].get('user_id') == ctx.verified_user_id

# ---- rule cancel_pending_order_status_must_be_pending on cancel_pending_order (ALL): The order status must be 'pending' before cancelling; it is checked from get_order_details.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked via get_order_details). If it is 'processed', 'delivered', or 'cancelled', do not cancel.
def cancel_pending_order_status_pending(args, data, ctx): return data['order'] is None or data['order'].get('status') == 'pending'

# ---- rule cancel_pending_order_reason_allowed on cancel_pending_order (ANY): The cancellation reason must be either 'no longer needed' or 'ordered by mistake'. Other reasons are not acceptable.
# [conversation/verified] The reason is 'no longer needed', as stated by the user.
def cancel_pending_order_reason_no_longer_needed(args, data, ctx): return args.get('reason') == 'no longer needed'

# [conversation/verified] The reason is 'ordered by mistake', as stated by the user.
def cancel_pending_order_reason_ordered_by_mistake(args, data, ctx): return args.get('reason') == 'ordered by mistake'

# ---- rule cancel_pending_order_order_id_grounded on cancel_pending_order (ALL): The order id must come from the user or from records looked up in this conversation, never invented.
# [conversation/verified] The order id must be grounded in what the user provided or confirmed (ctx.user_mentioned(order_id)). Do not invent an order id.
def cancel_pending_order_order_id_user_mentioned(args, data, ctx): return ctx.user_mentioned(args['order_id'])

# ---- rule cancel_pending_order_user_confirmed_order_id_and_reason on cancel_pending_order (ALL): The user must explicitly confirm the order id and the cancellation reason before the cancellation is executed.
# [conversation/verified] The user must have said 'yes' to an agent message that lists the order id (ctx.confirmation_mentions(order_id)). Otherwise, list the order id and reason and ask for confirmation.
def cancel_pending_order_confirmation_mentions_order_id(args, data, ctx): return ctx.confirmation_mentions(args['order_id'])

# [conversation/verified] The agent message the user said 'yes' to must also state the cancellation reason (ctx.confirmation_mentions(reason)).
def cancel_pending_order_confirmation_mentions_reason(args, data, ctx): return ctx.confirmation_mentions(args['reason'])

# ---- rule cancel_pending_order_explicit_yes_before_action on cancel_pending_order (ALL): Before any database-updating action, the agent must list the action details and obtain an explicit 'yes' from the user.
# [conversation/verified] The latest user message must be an explicit 'yes' to the cancellation details the agent just described (ctx.user_confirmed). If not, list the details and ask for explicit confirmation first.
def cancel_pending_order_user_explicit_yes(args, data, ctx): return ctx.user_confirmed

# ---- rule exchange_delivered_order_items_authenticated on exchange_delivered_order_items (ALL): The user must be authenticated (user id located via email, or name + zip code) before the exchange is processed.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [conversation/verified] The user identity must be authenticated first by locating their user id via email or name + zip code. If not, authenticate the user before proceeding.
def exchange_delivered_order_items_user_authenticated(args, data, ctx):
    return bool(ctx.verified_user_id)

# ---- rule exchange_delivered_order_items_own_order_only on exchange_delivered_order_items (ALL): The exchange may only be done for an order owned by the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order must belong to the authenticated user id (checked via get_order_details against the verified user). Deny requests for other users' orders.
def exchange_delivered_order_items_order_belongs_to_verified_user(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o.get('user_id') == ctx.verified_user_id

# ---- rule exchange_delivered_order_items_order_status_delivered on exchange_delivered_order_items (ALL): The order must be delivered to be exchanged.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (check it with get_order_details before exchanging).
def exchange_delivered_order_items_status_is_delivered(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o.get('status') == 'delivered'

# ---- rule exchange_delivered_order_items_once_per_order on exchange_delivered_order_items (ALL): An order can only be exchanged once by the agent.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [conversation/verified] This order must not already have had an exchange or modify-items action executed in this conversation.
def exchange_delivered_order_items_not_already_exchanged(args, data, ctx):
    if ctx.times_executed('exchange_delivered_order_items', order_id=args['order_id']) != 0:
        return False
    o = data['order']
    if o is None:
        return True
    return not o.get('exchange_items')

# ---- rule exchange_delivered_order_items_items_belong_to_order on exchange_delivered_order_items (ALL): Each item to be exchanged must be an item of the order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] Every id in item_ids must be among the items ordered in this order (check with get_order_details).
def exchange_delivered_order_items_item_ids_in_order(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    ids = [it.get('item_id') for it in o.get('items', [])]
    return all(i in ids for i in args['item_ids'])

# ---- rule exchange_delivered_order_items_new_items_valid on exchange_delivered_order_items (ALL): Each new item must be an available item of the same product as the item it replaces, with a different product option.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
#   fetch products = get_product_details({'product_id': "item['product_id']"}) for item in (data['order'] or {}).get('items', [])
# [data/verified] new_item_ids must have the same length as item_ids, with each new item matching the item at the same position and being the same product.
def exchange_delivered_order_items_new_item_ids_aligned(args, data, ctx):
    return len(args['item_ids']) == len(args['new_item_ids'])

# [data/verified] Each new item must be available in inventory (check with get_item_details).
def exchange_delivered_order_items_new_item_available(args, data, ctx):
    for n in data['new_items']:
        if n is not None and not n.get('available'):
            return False
    return True

# [data/verified] No product type change is allowed; each new item must belong to the same product as the original item.
def exchange_delivered_order_items_no_product_type_change(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    items = o.get('items', [])
    prods = data['products']
    ok = True
    for i, nid in enumerate(args['new_item_ids']):
        oid = args['item_ids'][i] if i < len(args['item_ids']) else None
        for k, it in enumerate(items):
            if it.get('item_id') == oid and k < len(prods) and prods[k] is not None:
                if nid not in prods[k].get('variants', {}):
                    ok = False
    return ok

# ---- rule exchange_delivered_order_items_payment_method_valid on exchange_delivered_order_items (ALL): The user must provide a payment method to pay or receive the price difference, and it must be valid for the order.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [conversation/verified] The payment method id must be one the user provided or one from the user or order details; ask the user which payment method to use.
def exchange_delivered_order_items_payment_method_provided_by_user(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# [data/verified] If the payment method is a gift card, its balance must cover the price difference (check with get_user_details).
def exchange_delivered_order_items_gift_card_covers_difference(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    pm = u.get('payment_methods', {}).get(args['payment_method_id'])
    if pm is None or pm.get('source') != 'gift_card':
        return True
    o = data['order'] or {}
    old = {it.get('item_id'): it.get('price', 0) for it in o.get('items', [])}
    new_total = sum(n.get('price', 0) for n in data['new_items'] if n is not None)
    old_total = sum(old.get(i, 0) for i in args['item_ids'])
    return pm.get('balance', 0) >= new_total - old_total

# ---- rule exchange_delivered_order_items_explicit_confirmation on exchange_delivered_order_items (ALL): Before the exchange, the agent must list the exchange details and obtain explicit user confirmation (yes).
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [conversation/verified] The user must explicitly answer 'yes' to the exchange details the agent listed, including the order id.
def exchange_delivered_order_items_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The order id must be confirmed by the user in the message they said yes to.
def exchange_delivered_order_items_order_id_confirmed(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule exchange_delivered_order_items_all_items_collected on exchange_delivered_order_items (ALL): All items to be exchanged must be collected before the call, and the user must confirm no other items need changing.
# [llm/llm] Remind the customer to confirm they have provided all items they want to exchange before proceeding.

# ---- rule find_user_id_by_name_zip_email_first on find_user_id_by_name_zip (ANY): Authenticate by email first. Only call find_user_id_by_name_zip if the user was not found by email or cannot remember their email.
# [conversation/verified] find_user_id_by_email must already have been tried and returned that the user was not found. If not, ask for the email and call find_user_id_by_email first.
def find_user_id_by_name_zip_email_lookup_failed(args, data, ctx): return ctx.times_executed('find_user_id_by_email') > 0

# [conversation/verified] The user must have said they cannot remember their email. If not, ask for the email address first.
def find_user_id_by_name_zip_user_cannot_recall_email(args, data, ctx): return False

# ---- rule find_user_id_by_name_zip_values_from_user on find_user_id_by_name_zip (ALL): The first name, last name and zip code must be provided by the user, not invented by the agent, and the user must not already be authenticated as a different user.
# [conversation/verified] The first name, last name and zip code must be the values the user actually provided. Ask the user for any missing value.
def find_user_id_by_name_zip_values_grounded(args, data, ctx): return ctx.user_mentioned(args.get('first_name'), args.get('last_name'), args.get('zip'))

# [conversation/verified] Only one user may be helped per conversation. If a different user is already verified, deny this request.
def find_user_id_by_name_zip_single_user_session(args, data, ctx): return ctx.verified_user_id is None

# ---- rule find_user_id_by_name_zip_same_requester on find_user_id_by_name_zip (ALL): The name and zip must belong to the person requesting service, not another user's account.
# [llm/llm] The name and zip must be those of the person making the request. Do not look up another person's account to act on their behalf.

# ---- rule find_user_id_by_name_zip_one_tool_call_at_a_time on find_user_id_by_name_zip (ALL): Make at most one tool call at a time and do not send a user-facing message in the same turn as a tool call.
# [llm/llm] Do not call this tool in the same turn as a message to the user, and do not make more than one tool call at a time.

# ---- rule find_user_id_by_email_rule_authenticate_with_email on find_user_id_by_email (ALL): Authenticate the user at the beginning of the conversation by locating their user id via email (or name plus zip code).
# [conversation/verified] The email passed to the lookup must be the email the user provided in the conversation. If the user has not given an email, ask for it or use name plus zip code instead.
def find_user_id_by_email_cond_email_provided_by_user(args, data, ctx):
    return ctx.user_mentioned(args['email'])

# ---- rule find_user_id_by_email_rule_one_user_per_conversation on find_user_id_by_email (ANY): Only one user may be helped per conversation; requests for any other user must be denied.
#   fetch lookup = find_user_id_by_email({'email': "args['email']"})
# [conversation/verified] No user has been authenticated yet in this conversation (ctx.verified_user_id is None), so this lookup establishes the one user being served.
def find_user_id_by_email_cond_no_user_verified_yet(args, data, ctx):
    return ctx.verified_user_id is None

# [data/verified] The user id returned for this email must equal the already verified user id (ctx.verified_user_id). If it differs, deny the request because it concerns another user.
def find_user_id_by_email_cond_email_matches_verified_user(args, data, ctx):
    return data.get('lookup') is None or data.get('lookup') == ctx.verified_user_id

# ---- rule find_user_id_by_email_rule_no_invented_information on find_user_id_by_email (ALL): Do not make up information; the email used for lookup must come from the user.
# [conversation/verified] The email must be grounded in what the user said. Do not invent or guess an email address.
def find_user_id_by_email_cond_email_grounded(args, data, ctx):
    return ctx.user_mentioned(args['email'])

# ---- rule get_order_details_rule_authenticated on get_order_details (ALL): The user must be authenticated before looking up any order.
# [conversation/verified] The user must first be authenticated by email, or by name and zip code, before any order lookup. If not, authenticate the user first (ctx.verified_user_id must be set).
def get_order_details_cond_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_order_details_rule_own_order_only on get_order_details (ALL): Only the authenticated user's own orders may be looked up.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must match the authenticated user id. If the order belongs to another user, deny the request.
def get_order_details_cond_order_owned_by_verified_user(args, data, ctx): return data['order'] is None or data['order']['user_id'] == ctx.verified_user_id

# ---- rule get_product_details_user_authenticated on get_product_details (ALL): The user must be authenticated before product information is looked up.
# [conversation/verified] The user must first be authenticated by email, or by name plus zip code, before product details are retrieved (ctx.verified_user_id must be set). If not, authenticate the user first.
def get_product_details_verified_user(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_product_details_product_id_grounded on get_product_details (ALL): The product id must come from what the user provided or from records retrieved in this conversation, not be invented.
# [conversation/verified] The product_id must be grounded in the user's message or in a tool output seen in this conversation. Do not guess or make up a product id.
def get_product_details_product_id_from_conversation(args, data, ctx): return ctx.user_mentioned(args['product_id'])

# ---- rule get_item_details_user_authenticated on get_item_details (ALL): The user must be authenticated before looking up item details.
# [conversation/verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before looking up the item.
def get_item_details_user_authenticated_check(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_item_details_item_id_grounded on get_item_details (ALL): The item id must come from the user or from records retrieved in this conversation, not be invented.
# [conversation/verified] The item_id must be provided by the user or appear in order or user records retrieved in this conversation (checked with ctx.user_mentioned). Do not guess or make up an item id.
def get_item_details_item_id_grounded_check(args, data, ctx):
    return ctx.user_mentioned(args['item_id'])

# ---- rule get_item_details_only_authenticated_user_scope on get_item_details (ALL): Item lookups must serve only the authenticated user's requests.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch user_orders = get_order_details({'order_id': 'order_id'}) for item in user['orders']
# [conversation/unverified] The lookup must relate to the authenticated user's own orders, profile, or related products. If the request concerns another user, deny it.
def get_item_details_only_authenticated_user_scope_check(args, data, ctx):
    if ctx.verified_user_id is None:
        return False
    if 'user_orders' not in data:
        return True
    orders = data['user_orders']
    if orders is None:
        return True
    for order in orders:
        if order is None:
            return True
    for order in orders:
        for item in order['items']:
            if item['item_id'] == args['item_id']:
                return True
    return False

# ---- rule get_item_details_item_id_not_product_id on get_item_details (ALL): The argument must be an item id, not a product id.
# [llm/llm] Confirm the value is an item id (variant item) and not a product id. If only a product id is known, use get_product_details or the order details to find the correct item id first.

# ---- rule get_item_details_single_tool_call on get_item_details (ALL): Only one tool call may be made at a time, and not together with a user response.
# [llm/llm] Make this call alone, without also responding to the user in the same turn.

# ---- rule get_user_details_authenticated_first on get_user_details (ALL): The user must be authenticated before get_user_details is called, even if the user already provided a user id.
# [conversation/verified] The user must first be authenticated by email or by name + zip code (ctx.verified_user_id must be set). Ask for an email or name + zip code and authenticate before looking up any user details.
def get_user_details_verified_user_exists(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_user_details_own_record_only on get_user_details (ALL): get_user_details may only be called for the authenticated user's own user id.
# [conversation/verified] The user_id argument must equal the authenticated user's id (ctx.verified_user_id). Deny any request to look up details of another user.
def get_user_details_user_id_matches_verified(args, data, ctx):
    return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule get_user_details_in_scope_request on get_user_details (ALL): get_user_details may only be used to answer a request for the authenticated user's own profile or order information.
# [llm/llm] The lookup must serve a request for information about the authenticated user's own profile or orders. Requests outside this scope must be denied or transferred.

# ---- rule list_all_product_types_authenticated_user on list_all_product_types (ALL): The user must be authenticated (ctx.verified_user_id must be set via find_user_id_by_email or find_user_id_by_name_zip) before listing product types. If not authenticated, ask for email, or name and zip code, first.
# [conversation/verified] The user identity must already be authenticated (ctx.verified_user_id is set). If it is not, authenticate the user by email or by name + zip code before listing product types.
def list_all_product_types_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule list_all_product_types_in_scope on list_all_product_types (ALL): The product listing must serve a request within the agent's scope of providing product information to the authenticated user.
# [llm/llm] The user's request must be for information about related products (or orders/profile) that the agent is allowed to provide. If the request is for something outside this scope, deny it or transfer to a human agent if it cannot be handled.

# ---- rule modify_pending_order_address_authenticated on modify_pending_order_address (ALL): The user must be authenticated before the shipping address of an order is modified.
# [conversation/verified] ctx.verified_user_id must be set. If it is not, authenticate the user first by email or by name + zip code.
def modify_pending_order_address_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_address_own_order on modify_pending_order_address (ALL): The order must belong to the authenticated user. Requests about other users' orders must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The user_id on the order (from get_order_details) must equal ctx.verified_user_id. If it does not, deny the request.
def modify_pending_order_address_order_owner_matches(args, data, ctx):
    rec = data['order']
    if rec is None:
        return True
    if 'returns' in rec:
        rec = rec['returns']
    return rec.get('user_id') == ctx.verified_user_id

# ---- rule modify_pending_order_address_status_pending on modify_pending_order_address (ALL): The order must be pending before its shipping address can be modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (check it with get_order_details). If it is not, deny the address change.
def modify_pending_order_address_status_is_pending(args, data, ctx):
    rec = data['order']
    if rec is None:
        return True
    if 'returns' in rec:
        rec = rec['returns']
    return rec.get('status') == 'pending'

# ---- rule modify_pending_order_address_order_id_grounded on modify_pending_order_address (ALL): The order id must come from the user or from records looked up in this conversation, not be invented.
# [conversation/verified] The order id passed to the tool must be grounded in what the user provided or in a record looked up in this conversation.
def modify_pending_order_address_order_id_from_user(args, data, ctx):
    return ctx.user_mentioned(args['order_id'])

# ---- rule modify_pending_order_address_new_address_grounded on modify_pending_order_address (ALL): The new address values must be provided by the user, not invented by the agent.
# [conversation/verified] address1, address2, city, state, country and zip must all be grounded in what the user said. Ask the user for any missing part of the address.
def modify_pending_order_address_address_from_user(args, data, ctx):
    if args.get('address2'):
        return ctx.user_mentioned(args['address1'], args['address2'], args['city'], args['state'], args['country'], args['zip'])
    return ctx.user_mentioned(args['address1'], args['city'], args['state'], args['country'], args['zip'])

# ---- rule modify_pending_order_address_explicit_confirmation on modify_pending_order_address (ALL): Before the address is changed, the agent must list the order id and the new address and get an explicit 'yes' from the user.
# [conversation/verified] The user's latest message must be an explicit 'yes' to the action the agent just described, and that description must mention the order id and the new address. Otherwise ask for explicit confirmation.
def modify_pending_order_address_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['address1'], args['city'], args['zip'])

# ---- rule modify_pending_order_address_details_explained on modify_pending_order_address (ALL): The agent must explain the address modification details to the user before asking for confirmation.
# [llm/llm] Before asking for confirmation, the agent must clearly list the order id and the full new shipping address (address1, address2, city, state, country, zip) to the user.

# ---- rule modify_pending_order_items_rule_authenticated on modify_pending_order_items (ALL): The user must be authenticated before modifying items.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id set) via email or name+zip before any order modification. If not, authenticate first.
def modify_pending_order_items_cond_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_items_rule_own_order_only on modify_pending_order_items (ALL): Only the authenticated user's own order may be modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id (from get_order_details) must equal the authenticated user id. Otherwise deny the request.
def modify_pending_order_items_cond_order_owner(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_items_rule_status_pending on modify_pending_order_items (ALL): The order must be pending to modify its items.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (check via get_order_details). Otherwise deny the modification.
def modify_pending_order_items_cond_status_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_items_rule_once_only on modify_pending_order_items (ALL): Item modification can only be done once per order.
# [data/verified] modify_pending_order_items must not have already been executed successfully for this order (times_executed must be 0).
def modify_pending_order_items_cond_not_already_modified(args, data, ctx):
    return ctx.times_executed('modify_pending_order_items', order_id=args['order_id']) == 0

# ---- rule modify_pending_order_items_rule_same_product_available on modify_pending_order_items (ALL): Each item must be exchanged for an available item of the same product type but different option.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch products = get_product_details({'product_id': "item['product_id']"}) for item in data['order']['items'] if data['order'] else []
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] Each new item id must belong to the same product as the item it replaces (same position in the lists), and must have a different option. item_ids and new_item_ids must have equal length.
def modify_pending_order_items_cond_same_product(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    item_ids = args['item_ids']
    new_ids = args['new_item_ids']
    if len(item_ids) != len(new_ids):
        return False
    by_id = {}
    for it in order['items']:
        by_id[it['item_id']] = it
    prod_by_id = {}
    for p in data['products']:
        if p is not None:
            prod_by_id[p['product_id']] = p
    for i in range(len(item_ids)):
        old = item_ids[i]
        new = new_ids[i]
        if old not in by_id:
            return False
        old_item = by_id[old]
        prod = prod_by_id.get(old_item['product_id'])
        if prod is None:
            continue
        variants = prod['variants']
        if new not in variants:
            return False
        if variants[new]['options'] == old_item['options']:
            return False
    return True

# [data/verified] Each new item must be available in inventory (check via get_item_details).
def modify_pending_order_items_cond_new_item_available(args, data, ctx):
    for n in data['new_items']:
        if n is not None and not n['available']:
            return False
    return True

# ---- rule modify_pending_order_items_rule_payment_method on modify_pending_order_items (ALL): The user must provide a valid payment method for the price difference.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [conversation/verified] The user must explicitly provide the payment method to pay or receive the refund of the price difference, and it must be one of the user's payment methods in their profile.
def modify_pending_order_items_cond_payment_provided(args, data, ctx):
    pm = args['payment_method_id']
    user = data['user']
    if user is None:
        return ctx.user_mentioned(pm)
    if pm not in user['payment_methods']:
        return False
    return ctx.user_mentioned(pm)

# [data/verified] If the payment method is a gift card, its balance must cover the price difference (check via get_user_details).
def modify_pending_order_items_cond_gift_card_balance(args, data, ctx):
    order = data['order']
    user = data['user']
    if order is None or user is None:
        return True
    pm = args['payment_method_id']
    m = user['payment_methods'].get(pm)
    if m is None or m['source'] != 'gift_card':
        return True
    diff = 0
    for n in data['new_items']:
        if n is not None:
            diff += n['price']
    for oid in args['item_ids']:
        for it in order['items']:
            if it['item_id'] == oid:
                diff -= it['price']
    return m['balance'] >= diff

# ---- rule modify_pending_order_items_rule_explicit_confirmation on modify_pending_order_items (ALL): The user must explicitly confirm the order and the item change details before the update.
# [conversation/verified] The user must explicitly answer 'yes' to the agent's description of the order id and item changes listed right before the call.
def modify_pending_order_items_cond_user_yes(args, data, ctx):
    return ctx.user_confirmed and ctx.confirmation_mentions(args['order_id'])

# ---- rule modify_pending_order_items_rule_items_grounded on modify_pending_order_items (ALL): The item ids to modify must come from what the user stated.
# [conversation/verified] The item ids to be modified and their replacement ids must be grounded in what the user provided or confirmed, not invented by the agent.
def modify_pending_order_items_cond_items_mentioned(args, data, ctx):
    return ctx.user_mentioned(args['item_ids']) and ctx.user_mentioned(args['new_item_ids'])

# ---- rule modify_pending_order_items_rule_confirm_all_items on modify_pending_order_items (ALL): The agent must remind the user to confirm all items they want to modify have been provided.
# [llm/llm] Before calling the tool, remind the customer to confirm they have provided all the items they want to modify, since this action can only be done once.

# ---- rule modify_pending_order_payment_authenticated on modify_pending_order_payment (ALL): The user must be authenticated (user id located by email or name + zip) before this tool is called.
# [conversation/verified] The user must be authenticated via email or name + zip code first (ctx.verified_user_id must be set). If not, authenticate the user before doing anything else.
def modify_pending_order_payment_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_payment_own_order_only on modify_pending_order_payment (ALL): The order must belong to the authenticated user, and the agent may only serve that one user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must match the verified user id (check with get_order_details). If not, deny the request.
def modify_pending_order_payment_order_owned_by_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_payment_status_pending on modify_pending_order_payment (ALL): The order must be in pending status.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked with get_order_details). If it is not pending, the payment method cannot be modified.
def modify_pending_order_payment_order_status_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_payment_explicit_confirmation on modify_pending_order_payment (ALL): The user must explicitly confirm the payment modification before the database is updated.
# [conversation/verified] The user must explicitly say yes to the described payment modification, and that message must mention the order id.
def modify_pending_order_payment_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The agent message the user confirmed must list the order id and the new payment method details.
def modify_pending_order_payment_confirmation_mentions_order(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['payment_method_id'])

# ---- rule modify_pending_order_payment_single_different_method on modify_pending_order_payment (ALL): The new payment method must be a single payment method different from the order's original payment method.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The payment_method_id must differ from the order's original payment method (check with get_order_details). If it is the same, ask the user to choose a different method.
def modify_pending_order_payment_different_from_original(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    for p in order['payment_history']:
        if p['transaction_type'] == 'payment' and p['payment_method_id'] == args['payment_method_id']:
            return False
    return True

# ---- rule modify_pending_order_payment_method_belongs_to_user on modify_pending_order_payment (ALL): The new payment method must exist in the user's profile.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_method_id must be one of the payment methods on the user's profile (check with get_user_details). If not, ask the user to choose one that exists.
def modify_pending_order_payment_method_in_user_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['payment_method_id'] in user['payment_methods'].keys()

# ---- rule modify_pending_order_payment_gift_card_balance on modify_pending_order_payment (ANY): If the new payment method is a gift card, its balance must cover the order total.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The new payment method is not a gift card (payment_method_id does not start with 'gift_card').
def modify_pending_order_payment_not_gift_card(args, data, ctx):
    return not args['payment_method_id'].startswith('gift_card')

# [data/verified] The gift card balance must be at least the order total (check with get_user_details and get_order_details). If not, the user must choose another payment method.
def modify_pending_order_payment_gift_card_covers_total(args, data, ctx):
    pm = args['payment_method_id']
    if not pm.startswith('gift_card'):
        return True
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    methods = user.get('payment_methods', {})
    card = methods.get(pm)
    if card is None:
        return True
    total = 0.0
    for p in order['payment_history']:
        if p['transaction_type'] == 'payment':
            total += p['amount']
    return card['balance'] >= total

# ---- rule modify_pending_order_payment_method_grounded_in_user_input on modify_pending_order_payment (ALL): The payment method id must come from the user's request or from records looked up in this conversation, not be invented.
# [conversation/verified] The payment_method_id must be something the user mentioned or that appears in the user or order details. Do not invent payment method ids.
def modify_pending_order_payment_method_id_grounded(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# ---- rule modify_user_address_authenticated_user on modify_user_address (ALL): The user must be authenticated before the default address is changed.
# [conversation/verified] The user must first be authenticated by email, or by name and zip code, before changing the address. If not, authenticate the user first.
def modify_user_address_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_user_address_own_account_only on modify_user_address (ALL): The address change must be for the authenticated user's own profile only.
# [conversation/verified] The user_id argument must equal the authenticated user's id. Deny requests to change the address of any other user.
def modify_user_address_user_id_matches_verified(args, data, ctx):
    return ctx.verified_user_id is None or args.get("user_id") == ctx.verified_user_id

# [conversation/verified] The request must be to modify the user's default user address, which is within the agent's scope.
def modify_user_address_is_default_address_request(args, data, ctx):
    return ctx.confirmation_mentions("default")

# ---- rule modify_user_address_explicit_confirmation on modify_user_address (ALL): The agent must list the new address and get an explicit yes from the user before updating the database.
# [conversation/verified] The user must explicitly confirm with 'yes' to the address change described by the agent right before the call.
def modify_user_address_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The confirmed agent message must list the full new address (address1, city, state, zip, country).
def modify_user_address_confirmation_mentions_address(args, data, ctx):
    return ctx.confirmation_mentions(args["address1"], args["city"], args["state"], args["zip"], args["country"])

# ---- rule modify_user_address_values_grounded on modify_user_address (ALL): The new address values must come from what the user provided, not be invented by the agent.
# [conversation/verified] The address1, city, state, zip and country values must be provided by the user. Do not invent or guess any of them.
def modify_user_address_street_city_state_zip_country_grounded(args, data, ctx):
    return ctx.user_mentioned(args["address1"], args["city"], args["state"], args["zip"], args["country"])

# [llm/llm] The address2 value must be what the user provided, or empty if the user gave no second line. Do not invent it.

# ---- rule return_delivered_order_items_user_authenticated on return_delivered_order_items (ALL): The user must be authenticated by email or name plus zip code before any return is processed.
# [conversation/verified] The user must be authenticated first (ctx.verified_user_id must be set). If not, authenticate the user by email or by name plus zip code before continuing.
def return_delivered_order_items_user_authenticated_cond(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule return_delivered_order_items_order_belongs_to_user on return_delivered_order_items (ALL): The order must belong to the authenticated user; requests about any other user's order must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked from get_order_details). If not, deny the request.
def return_delivered_order_items_order_owner_matches(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    if 'returns' in o:
        o = o['returns']
    return o['user_id'] == ctx.verified_user_id

# ---- rule return_delivered_order_items_order_delivered on return_delivered_order_items (ALL): Only delivered orders can be returned.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (checked from get_order_details). If not, the order cannot be returned.
def return_delivered_order_items_status_delivered(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    if 'returns' in o:
        o = o['returns']
    return o['status'] == 'delivered'

# ---- rule return_delivered_order_items_items_in_order on return_delivered_order_items (ALL): Every item to be returned must be an item of the order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] Each item id in item_ids must be among the items ordered in this order (checked from get_order_details).
def return_delivered_order_items_items_belong_to_order(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    if 'returns' in o:
        o = o['returns']
    ids = [it['item_id'] for it in o['items']]
    for i in args['item_ids']:
        if i not in ids:
            return False
    return True

# ---- rule return_delivered_order_items_user_provided_items on return_delivered_order_items (ALL): The list of items to return must come from the user.
# [conversation/verified] The item ids to return must be grounded in what the user stated or confirmed. Ask the user which items they want to return if not provided.
def return_delivered_order_items_items_mentioned_by_user(args, data, ctx):
    return ctx.user_mentioned(*args['item_ids'])

# ---- rule return_delivered_order_items_payment_method_valid on return_delivered_order_items (ANY): The refund must go to the order's original payment method or an existing gift card, and the user must provide it.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] payment_method_id equals the original payment method used for the order (checked from get_order_details).
def return_delivered_order_items_payment_is_original(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    if 'returns' in o:
        o = o['returns']
    for p in o['payment_history']:
        if p['transaction_type'] == 'payment' and p['payment_method_id'] == args['payment_method_id']:
            return True
    return False

# [data/verified] payment_method_id is a gift card that exists in the user's profile (checked from get_user_details).
def return_delivered_order_items_payment_is_existing_gift_card(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    if 'returns' in u:
        u = u['returns']
    pm = u['payment_methods']
    pid = args['payment_method_id']
    return pid in pm and pm[pid]['source'] == 'gift_card'

# ---- rule return_delivered_order_items_payment_provided_by_user on return_delivered_order_items (ALL): The user must provide the payment method that receives the refund.
# [conversation/verified] The payment_method_id must be grounded in what the user stated or confirmed. Ask the user which payment method should receive the refund if not provided.
def return_delivered_order_items_payment_mentioned_by_user(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# ---- rule return_delivered_order_items_confirm_order_and_items on return_delivered_order_items (ALL): The user must explicitly confirm the order id and item list before the return is executed.
# [conversation/verified] The user must reply with an explicit 'yes' to the agent's description of the return details. Ask for explicit confirmation if not received.
def return_delivered_order_items_explicit_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The agent's message the user said yes to must mention the order id being returned.
def return_delivered_order_items_confirmation_mentions_order(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule return_delivered_order_items_confirm_all_items_listed on return_delivered_order_items (ALL): The agent should remind the user to confirm all items they want returned have been provided.
# [llm/llm] Before the return is confirmed, remind the user to confirm they have provided all items they want to return.

# ---- rule transfer_to_human_agents_scope_check on transfer_to_human_agents (ANY): The agent may transfer only if the user explicitly asks for a human agent or the request cannot be handled within the agent's policy scope and tools.
# [conversation/verified] The user explicitly asked to be transferred to a human agent in the conversation.
def transfer_to_human_agents_user_requested_human(args, data, ctx): return ctx.user_mentioned('human')

# [llm/llm] The user's request cannot be handled with the available tools and the policy, for example it falls outside cancel/modify/return/exchange of the user's own orders, address changes, or profile and order information.

# ---- rule transfer_to_human_agents_authenticated_user on transfer_to_human_agents (ALL): The user must be authenticated before the agent transfers them, since authentication is required at the beginning of the conversation.
# [conversation/verified] The user must be authenticated by locating their user id via email or name plus zip code before transfer.
def transfer_to_human_agents_user_verified(args, data, ctx): return bool(ctx.verified_user_id)

# ---- rule transfer_to_human_agents_own_records_only on transfer_to_human_agents (ALL): The transfer request must concern only the authenticated user and their own records, since the agent can help only one user per conversation.
# [llm/llm] The issue summarized for transfer must relate only to the authenticated user's own profile, orders, and requests, not to any other user.
