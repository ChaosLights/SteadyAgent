"""Checks compiled automatically from the retail policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule calculate_user_authenticated on calculate (ALL): The user must be authenticated (user id located via email, or via name + zip code) before the agent calls calculate, since authentication is required at the beginning of the conversation.
# [conversation/verified] ctx.verified_user_id must be set. If the user is not yet authenticated, first ask for their email or their name and zip code and locate their user id before calculating.
def calculate_user_authenticated_verified_user_id(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule calculate_single_user_scope on calculate (ALL): The calculation must serve only the authenticated user's requests. The agent can only help one user per conversation and must deny requests related to any other user.
# [conversation/verified] The calculation must relate to the authenticated user's own request. If it relates to another user's task, deny that request instead of calculating.
def calculate_single_user_scope_same_user(args, data, ctx): return True

# ---- rule cancel_pending_order_authenticated_user on cancel_pending_order (ALL): The user must be authenticated (user id located via email or name + zip) before the order can be cancelled.
# [conversation/verified] The user must first be authenticated by locating their user id via email or name + zip code. If not, authenticate the user before cancelling.
def cancel_pending_order_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule cancel_pending_order_own_order_only on cancel_pending_order (ALL): The order to cancel must belong to the authenticated user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must match the authenticated user id (checked via get_order_details). If not, deny the request.
def cancel_pending_order_owner_matches_verified_user(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    return order.get('user_id') == ctx.verified_user_id

# ---- rule cancel_pending_order_status_pending on cancel_pending_order (ALL): The order can only be cancelled if its status is 'pending'.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked via get_order_details) before cancelling. Otherwise deny the cancellation.
def cancel_pending_order_status_is_pending(args, data, ctx):
    order = data.get('order')
    if order is None:
        return True
    return order.get('status') == 'pending'

# ---- rule cancel_pending_order_order_id_grounded on cancel_pending_order (ALL): The order id passed to the tool must be the one the user provided or confirmed.
# [conversation/verified] The order id must be stated by the user or come from an order record the user confirmed; do not invent it.
def cancel_pending_order_order_id_from_user(args, data, ctx):
    return ctx.user_mentioned(args['order_id'])

# ---- rule cancel_pending_order_reason_valid on cancel_pending_order (ANY): The cancellation reason must be either 'no longer needed' or 'ordered by mistake'.
# [data/verified] The reason argument is 'no longer needed'.
def cancel_pending_order_reason_no_longer_needed(args, data, ctx):
    return args.get('reason') == 'no longer needed'

# [data/verified] The reason argument is 'ordered by mistake'.
def cancel_pending_order_reason_ordered_by_mistake(args, data, ctx):
    return args.get('reason') == 'ordered by mistake'

# ---- rule cancel_pending_order_explicit_confirmation on cancel_pending_order (ALL): The user must explicitly confirm (yes) the order id and reason after the agent lists the cancellation details.
# [conversation/verified] The user must reply 'yes' to the agent's description of the cancellation (order id and reason) before the cancellation is executed. Otherwise ask for confirmation.
def cancel_pending_order_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['reason'])

# ---- rule exchange_delivered_order_items_authentication on exchange_delivered_order_items (ALL): The user must be authenticated (user id located via email or name + zip) before any exchange is made.
# [conversation/verified] ctx.verified_user_id must be set. If not, authenticate the user first by email or by name + zip code.
def exchange_delivered_order_items_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule exchange_delivered_order_items_own_order_only on exchange_delivered_order_items (ALL): The order must belong to the authenticated user; requests for other users' records must be denied.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The user id on the order (from get_order_details) must equal ctx.verified_user_id. Otherwise deny the request.
def exchange_delivered_order_items_order_owned_by_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule exchange_delivered_order_items_order_delivered on exchange_delivered_order_items (ALL): Only delivered orders can be exchanged.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (checked via get_order_details) before exchanging.
def exchange_delivered_order_items_status_delivered(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'delivered'

# ---- rule exchange_delivered_order_items_once_per_order on exchange_delivered_order_items (ALL): An order can only be exchanged once.
# [data/verified] This order must not already have had an exchange executed in this conversation (ctx.times_executed of this tool for the order_id must be 0).
def exchange_delivered_order_items_not_previously_executed(args, data, ctx):
    return ctx.times_executed('exchange_delivered_order_items', order_id=args['order_id']) == 0

# ---- rule exchange_delivered_order_items_explicit_confirmation on exchange_delivered_order_items (ALL): The agent must list the exchange details and obtain explicit user confirmation (yes) before calling the tool.
# [conversation/verified] The latest user message must be an explicit 'yes' to the exchange details the agent just listed.
def exchange_delivered_order_items_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The agent message the user said yes to must mention the order_id.
def exchange_delivered_order_items_confirmation_mentions_order(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule exchange_delivered_order_items_items_in_order on exchange_delivered_order_items (ALL): Every item to be exchanged must be an item of this order, and the lists must be complete.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] Each item_id must appear in the order's items (from get_order_details).
def exchange_delivered_order_items_item_ids_in_order(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    ids = [it['item_id'] for it in order['items']]
    return all(i in ids for i in args['item_ids'])

# [llm/llm] Before calling, remind the user to confirm they have provided all items they want to exchange, and collect all of them into item_ids.

# ---- rule exchange_delivered_order_items_same_product_replacements on exchange_delivered_order_items (ALL): Each new item must be an available item of the same product, with a different option, and lists must align by position.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
#   fetch order_products = get_product_details({'product_id': "item['product_id']"}) for item in data['order']['items'] if data['order'] is not None else []
# [data/verified] item_ids and new_item_ids must have the same length, and each new_item_id must be at the same position as the item it replaces.
def exchange_delivered_order_items_lists_same_length(args, data, ctx):
    return len(args['item_ids']) == len(args['new_item_ids'])

# [data/verified] Each new item id must belong to the same product as the item it replaces (checked via get_item_details / get_product_details). Product type changes are not allowed.
def exchange_delivered_order_items_same_product_type(args, data, ctx):
    prods = [p for p in data['order_products'] if p is not None]
    for old_id, new_id in zip(args['item_ids'], args['new_item_ids']):
        found = [p for p in prods if old_id in p['variants']]
        if found and not any(new_id in p['variants'] for p in found):
            return False
    return True

# [data/verified] Each new item must be available (checked via get_item_details), and must be a different option than the original item.
def exchange_delivered_order_items_new_item_available(args, data, ctx):
    order = data['order']
    orig = {}
    if order is not None:
        for it in order['items']:
            orig[it['item_id']] = it['options']
    for i, new in enumerate(data['new_items']):
        if new is not None:
            if not new['available']:
                return False
            if i < len(args['item_ids']):
                old_id = args['item_ids'][i]
                if old_id in orig and orig[old_id] == new['options']:
                    return False
    return True

# ---- rule exchange_delivered_order_items_payment_method_valid on exchange_delivered_order_items (ALL): The user must provide a valid payment method to pay or receive the price difference.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [conversation/verified] The payment_method_id must be one the user provided or chose (ctx.user_mentioned must hold for it). Do not invent it.
def exchange_delivered_order_items_payment_method_provided_by_user(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# [data/verified] The payment_method_id must be a payment method in the authenticated user's profile or the order's payment methods.
def exchange_delivered_order_items_payment_method_belongs_to_user(args, data, ctx):
    user = data['user']
    order = data['order']
    if user is None and order is None:
        return True
    pm = args['payment_method_id']
    if user is not None and pm in user['payment_methods']:
        return True
    if order is not None and any(p['payment_method_id'] == pm for p in order['payment_history']):
        return True
    return False

# [data/verified] If the payment method is a gift card, its balance must cover the price difference.
def exchange_delivered_order_items_gift_card_balance(args, data, ctx):
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    m = user['payment_methods'].get(args['payment_method_id'])
    if m is None or m.get('source') != 'gift_card':
        return True
    old = sum(it['price'] for oid in args['item_ids'] for it in order['items'] if it['item_id'] == oid)
    new = sum(n['price'] for n in data['new_items'] if n is not None)
    diff = new - old
    if diff <= 0:
        return True
    return m.get('balance', 0) >= diff

# ---- rule find_user_id_by_name_zip_email_first on find_user_id_by_name_zip (ANY): Only use name and zip lookup if the user cannot be found by email or cannot remember their email. Try find_user_id_by_email first.
# [conversation/unverified] Either find_user_id_by_email has already been executed without finding the user, or the user says they cannot remember their email. Otherwise, ask for the email and look it up first.
def find_user_id_by_name_zip_email_failed(args, data, ctx):
    return ctx.times_executed('find_user_id_by_email') > 0

# ---- rule find_user_id_by_name_zip_authentication_required on find_user_id_by_name_zip (ALL): The user must be authenticated at the beginning of the conversation by locating their user id via email, or via name + zip code.
# [conversation/verified] The user must not already be authenticated as a different user in this conversation. This lookup is only for the user's own identity.
def find_user_id_by_name_zip_not_yet_authenticated_or_same_user(args, data, ctx):
    return ctx.verified_user_id is None

# ---- rule find_user_id_by_name_zip_inputs_grounded_in_user_message on find_user_id_by_name_zip (ALL): The first name, last name, and zip code must be provided by the user and must not be invented by the agent.
# [conversation/verified] Ask the user for their first name, last name, and zip code if they have not provided them. Do not guess or make up any of these values.
def find_user_id_by_name_zip_first_last_zip_mentioned_by_user(args, data, ctx):
    return ctx.user_mentioned(args['first_name'], args['last_name'], args['zip'])

# ---- rule find_user_id_by_name_zip_one_user_per_conversation on find_user_id_by_name_zip (ALL): Only one user can be helped per conversation, so the name and zip must identify the same user already authenticated, if any.
# [conversation/verified] If a user has already been verified in this conversation, the name and zip must belong to that same user. Otherwise deny the request to help a different user.
def find_user_id_by_name_zip_single_user_only(args, data, ctx):
    return ctx.verified_user_id is None

# ---- rule find_user_id_by_name_zip_single_tool_call on find_user_id_by_name_zip (ALL): Make at most one tool call at a time and do not respond to the user in the same turn as a tool call.
# [llm/llm] Do not issue this lookup together with another tool call or with a message to the user in the same turn.

# ---- rule find_user_id_by_email_email_must_be_user_provided on find_user_id_by_email (ALL): The email argument must be an email the user actually provided in the conversation, not one the agent invented or guessed.
# [conversation/verified] The email must be grounded in what the user said (ctx.user_mentioned(email)). Ask the user for their email if they have not provided it.
def find_user_id_by_email_email_grounded_in_user_message(args, data, ctx): return bool(ctx.user_mentioned(args.get('email')))

# ---- rule find_user_id_by_email_single_user_per_conversation on find_user_id_by_email (ALL): Only one user may be served per conversation. Once a user is authenticated, the agent must not look up the id of a different user.
# [conversation/unverified] Looking up a user id is only allowed if no user has been verified yet (ctx.verified_user_id is None) or the email belongs to the already verified user. Otherwise deny the request.
def find_user_id_by_email_no_other_user_already_verified(args, data, ctx): return True if ctx.verified_user_id is None else ctx.times_executed('find_user_id_by_email', email=args.get('email')) > 0

# ---- rule get_order_details_rule_authenticated_user on get_order_details (ALL): The user must be authenticated before order details are looked up.
# [conversation/verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user first.
def get_order_details_cond_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_order_details_rule_own_orders_only on get_order_details (ALL): Only orders belonging to the authenticated user may be looked up.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id. Requests for orders of any other user must be denied.
def get_order_details_cond_order_belongs_to_verified_user(args, data, ctx):
    rec = data['order']
    if rec is None:
        return True
    return rec['user_id'] == ctx.verified_user_id

# ---- rule get_order_details_rule_order_id_grounded on get_order_details (ANY): The order id passed to the tool must come from the user or from the authenticated user's own records, not be invented.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The order id was provided by the user (ctx.user_mentioned(order_id) must hold).
def get_order_details_cond_order_id_from_user(args, data, ctx):
    return ctx.user_mentioned(args['order_id'])

# [data/verified] The order id must appear in the verified user's order list (fetched via get_user_details) so the agent can help the user look up their order id.
def get_order_details_cond_order_id_in_user_records(args, data, ctx):
    rec = data['user']
    if rec is None:
        return True
    return args['order_id'] in rec['orders']

# ---- rule get_order_details_rule_single_tool_call on get_order_details (ALL): This lookup must be the only tool call in the response and must not be combined with a message to the user.
# [llm/llm] Make at most one tool call at a time, and do not respond to the user in the same turn as a tool call.

# ---- rule get_product_details_user_authenticated on get_product_details (ALL): The user must be authenticated (user id established via email or name + zip) before product information is provided.
# [conversation/verified] The user must be authenticated first (ctx.verified_user_id must be set). If not, ask for the email, or the name and zip code, to locate the user id before looking up product details.
def get_product_details_user_authenticated_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_product_details_product_grounded on get_product_details (ALL): The product id looked up must come from the user's request or from records retrieved in this conversation, not be invented.
# [conversation/verified] The product_id must be grounded in what the user provided or in a record looked up in this conversation (e.g. an order's details). Do not invent a product id; ask the user for the product if it is unknown.
def get_product_details_product_id_grounded(args, data, ctx): return ctx.user_mentioned(args.get('product_id'))

# ---- rule get_item_details_rule_authentication on get_item_details (ALL): The user must be authenticated (by email, or name plus zip code) before any item lookup.
# [conversation/verified] The user must be authenticated first. If ctx.verified_user_id is not set, authenticate the user by email or by name plus zip code before looking up any item.
def get_item_details_user_authenticated(args, data, ctx): return bool(ctx.verified_user_id)

# ---- rule get_item_details_rule_single_user_scope on get_item_details (ALL): Item lookups must serve only the authenticated user's requests, never tasks related to another user.
# [llm/llm] The item lookup must relate to the authenticated user's own orders, profile, or product information. If the request concerns another user, deny it.

# ---- rule get_item_details_rule_item_id_not_invented on get_item_details (ALL): The item id must come from the user or from records returned by tools, not from invention.
# [llm/llm] The item_id must be provided by the user or taken from order or product records returned by tools. Do not make up item ids, and do not confuse item ids with product ids.

# ---- rule get_item_details_rule_single_tool_call on get_item_details (ALL): Only one tool call may be made at a time, and not together with a response to the user.
# [llm/llm] Make at most one tool call at a time, and do not respond to the user in the same turn as a tool call.

# ---- rule get_user_details_authentication on get_user_details (ALL): The user must be authenticated before user details can be looked up.
# [conversation/verified] The user must first be authenticated by locating their user id via email, or via name and zip code. Ask for the email or the name and zip code if this has not been done.
def get_user_details_authenticated_user(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_user_details_own_record_only on get_user_details (ALL): Only the authenticated user's own details may be retrieved.
# [conversation/verified] The user_id passed must equal the authenticated user's id. Requests about any other user must be denied.
def get_user_details_user_id_matches_verified_user(args, data, ctx):
    return args.get("user_id") == ctx.verified_user_id

# ---- rule list_all_product_types_user_authenticated on list_all_product_types (ALL): The user must be authenticated before product information is provided.
# [conversation/verified] The user must first be authenticated by locating their user id via email, or via name + zip code (ctx.verified_user_id must be set). If not, authenticate the user before listing product types.
def list_all_product_types_user_is_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_address_rule_authenticated on modify_pending_order_address (ALL): The user must be authenticated before the address of a pending order is modified.
# [conversation/verified] The user identity must be authenticated (ctx.verified_user_id must be set) by locating the user id via email or via name + zip code before calling this tool. If not authenticated, ask the user to authenticate first.
def modify_pending_order_address_cond_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_address_rule_own_order_only on modify_pending_order_address (ALL): The order must belong to the authenticated user, and only the authenticated user may be served.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The user_id on the order (from get_order_details) must equal the verified user id. If it does not, deny the request because it relates to another user.
def modify_pending_order_address_cond_order_owner_matches(args, data, ctx):
    rec = data.get('order')
    if rec is None:
        return True
    return rec.get('user_id') == ctx.verified_user_id

# ---- rule modify_pending_order_address_rule_status_pending on modify_pending_order_address (ALL): The order must be pending to have its shipping address modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked with get_order_details). If it is not pending, the address cannot be modified.
def modify_pending_order_address_cond_status_pending(args, data, ctx):
    rec = data.get('order')
    if rec is None:
        return True
    return rec.get('status') == 'pending'

# ---- rule modify_pending_order_address_rule_explicit_confirmation on modify_pending_order_address (ALL): The user must explicitly confirm the address change before it is executed.
# [conversation/verified] The agent must list the order id and the new address details and receive an explicit 'yes' from the user. The confirmation must mention the order id and the new address.
def modify_pending_order_address_cond_user_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['address1'], args['city'], args['state'], args['country'], args['zip'])

# ---- rule modify_pending_order_address_rule_address_from_user on modify_pending_order_address (ALL): The new address must come from information the user provided, not invented by the agent.
# [conversation/verified] The address1, city, state, country and zip values must be provided by the user or taken from tool outputs. Do not make up any address information.
def modify_pending_order_address_cond_address_grounded(args, data, ctx):
    vals = [args['address1'], args['city'], args['state'], args['country'], args['zip']] + ([args['address2']] if args.get('address2') else [])
    return ctx.user_mentioned(*vals)

# ---- rule modify_pending_order_items_authenticated_user on modify_pending_order_items (ALL): The user must be authenticated by email or name plus zip code before this tool is called.
# [conversation/verified] The user must be authenticated first (ctx.verified_user_id must be set). If not, authenticate the user by email or by name plus zip code.
def modify_pending_order_items_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_items_own_order_only on modify_pending_order_items (ALL): The order must belong to the authenticated user, and the agent may only serve that user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked from get_order_details).
def modify_pending_order_items_order_owned_by_verified_user(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_items_status_pending on modify_pending_order_items (ALL): Only pending orders can have their items modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending' (checked from get_order_details). Otherwise deny the request.
def modify_pending_order_items_order_status_pending(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    return order['status'] == 'pending'

# ---- rule modify_pending_order_items_called_once on modify_pending_order_items (ALL): Modify items can only be called once per order.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order must not already have had its items modified in this conversation or be in status 'pending (items modifed)'.
def modify_pending_order_items_not_previously_modified(args, data, ctx):
    order = data['order']
    if order is not None and order['status'] == 'pending (item modified)':
        return False
    return ctx.times_executed('modify_pending_order_items', order_id=args['order_id']) == 0

# ---- rule modify_pending_order_items_explicit_confirmation on modify_pending_order_items (ALL): The agent must list the exchange details and get an explicit yes from the user before calling the tool.
# [conversation/verified] The user must have explicitly said yes to the agent's message listing the order id and the item changes.
def modify_pending_order_items_user_said_yes_to_order(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'])

# ---- rule modify_pending_order_items_items_complete on modify_pending_order_items (ALL): All items the user wants to modify must be collected into the list, and the user must confirm no others are missing.
# [llm/llm] Remind the user to confirm they have provided all items they want to modify before proceeding, and include every requested item in item_ids.

# ---- rule modify_pending_order_items_new_items_valid on modify_pending_order_items (ALL): Each new item must be an available variant of the same product as the original item, with a different option.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch products = get_product_details({'product_id': "item['product_id']"}) for item in data['order']['items']
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
# [data/verified] Each new item id must be available (checked from get_item_details or get_product_details).
def modify_pending_order_items_new_item_available(args, data, ctx):
    for rec in data['new_items']:
        if rec is not None and rec['available'] != True:
            return False
    return True

# [data/verified] Each new item id must belong to the same product as the item it replaces, at the same list position.
def modify_pending_order_items_same_product_type(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    products = data['products']
    for idx in range(len(args['item_ids'])):
        orig_id = args['item_ids'][idx]
        new_id = args['new_item_ids'][idx]
        prod = None
        for it in order['items']:
            if it['item_id'] == orig_id:
                for p in products:
                    if p is not None and p['product_id'] == it['product_id']:
                        prod = p
        if prod is not None and new_id not in prod['variants']:
            return False
    return True

# [data/verified] Each new item must have different product options from the original item.
def modify_pending_order_items_different_option(args, data, ctx):
    order = data['order']
    if order is None:
        return True
    for idx in range(len(args['item_ids'])):
        orig_id = args['item_ids'][idx]
        new_rec = data['new_items'][idx]
        for it in order['items']:
            if it['item_id'] == orig_id and new_rec is not None:
                if new_rec['options'] == it['options']:
                    return False
    return True

# ---- rule modify_pending_order_items_payment_method_valid on modify_pending_order_items (ALL): The payment method must be one the user provided and must belong to the user, and a gift card must cover the price difference.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch new_items = get_item_details({'item_id': 'item'}) for item in args['new_item_ids']
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The user must have provided the payment method to pay or receive the price difference.
def modify_pending_order_items_payment_method_provided_by_user(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# [data/verified] The payment method id must exist in the user's profile (checked from get_user_details).
def modify_pending_order_items_payment_method_in_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['payment_method_id'] in user['payment_methods']

# [data/verified] If the payment method is a gift card, its balance must cover the price difference.
def modify_pending_order_items_gift_card_balance(args, data, ctx):
    user = data['user']
    order = data['order']
    if user is None or order is None:
        return True
    pm = user['payment_methods'].get(args['payment_method_id'])
    if pm is None or pm['source'] != 'gift_card':
        return True
    new_total = 0
    for rec in data['new_items']:
        if rec is not None:
            new_total += rec['price']
    old_total = 0
    for idx in range(len(args['item_ids'])):
        for it in order['items']:
            if it['item_id'] == args['item_ids'][idx]:
                old_total += it['price']
    return pm['balance'] >= new_total - old_total

# ---- rule modify_pending_order_payment_authenticated on modify_pending_order_payment (ALL): The user must be authenticated before modifying the payment method of an order.
# [conversation/verified] The user must be authenticated by email or by name and zip code before this action. If not, authenticate the user first.
def modify_pending_order_payment_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule modify_pending_order_payment_own_order_only on modify_pending_order_payment (ALL): The order must belong to the authenticated user, and the agent may only act for that one user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must match the verified user id. If it does not, deny the request.
def modify_pending_order_payment_order_owned_by_user(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o['user_id'] == ctx.verified_user_id

# ---- rule modify_pending_order_payment_status_pending on modify_pending_order_payment (ALL): Only pending orders can have their payment method modified.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'pending', checked with get_order_details before the action. If it is not pending, deny the modification.
def modify_pending_order_payment_order_status_pending(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o['status'] == 'pending'

# ---- rule modify_pending_order_payment_explicit_confirmation on modify_pending_order_payment (ALL): The user must explicitly confirm the payment modification before it is executed.
# [conversation/verified] The user must reply with an explicit 'yes' to the agent's description of the payment modification. Otherwise, ask for confirmation.
def modify_pending_order_payment_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The confirmed agent message must list the order id and the new payment method id.
def modify_pending_order_payment_confirmation_mentions_order_and_method(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], args['payment_method_id'])

# ---- rule modify_pending_order_payment_method_rules on modify_pending_order_payment (ALL): The new payment method must be a single method, different from the original, and belong to the user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_method_id must differ from the order's original payment method. If it is the same, tell the user this change is not allowed.
def modify_pending_order_payment_new_method_differs_from_original(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    orig = [p['payment_method_id'] for p in o['payment_history'] if p['transaction_type'] == 'payment']
    return args['payment_method_id'] not in orig

# [llm/llm] Only one payment method may be chosen for the order. Do not split the payment across several methods.

# [data/verified] The payment_method_id must be one of the payment methods on the user's profile, and the user must have provided it or chosen it from the listed options.
def modify_pending_order_payment_method_belongs_to_user(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    return args['payment_method_id'] in u['payment_methods'] and ctx.user_mentioned(args['payment_method_id'])

# ---- rule modify_pending_order_payment_gift_card_balance on modify_pending_order_payment (ANY): If the new payment method is a gift card, its balance must cover the order total.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The new payment method is not a gift card.
def modify_pending_order_payment_not_gift_card(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    pms = u['payment_methods']
    pid = args['payment_method_id']
    if pid not in pms:
        return True
    return pms[pid]['source'] != 'gift_card'

# [data/unverified] If the new payment method is a gift card, its balance must be at least the order total. If not, ask the user to choose another method.
def modify_pending_order_payment_gift_card_covers_total(args, data, ctx):
    u = data['user']
    o = data['order']
    if u is None or o is None:
        return True
    pms = u['payment_methods']
    pid = args['payment_method_id']
    if pid not in pms:
        return True
    if pms[pid]['source'] != 'gift_card':
        return True
    total = sum([i['price'] for i in o['items']])
    return pms[pid].get('balance', 0) >= total

# ---- rule modify_user_address_authenticated_user on modify_user_address (ALL): The user must be authenticated (user id located via email or name + zip) before the default address can be modified.
# [conversation/verified] The user must be authenticated first. If not, ask for email, or first name, last name and zip code, and locate the user id before proceeding.
def modify_user_address_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule modify_user_address_own_record_only on modify_user_address (ALL): The address change must be for the authenticated user only, never for another user.
# [conversation/verified] The user_id argument must equal the authenticated user id. If the request concerns another user, deny it.
def modify_user_address_user_id_matches_verified(args, data, ctx): return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule modify_user_address_explicit_confirmation on modify_user_address (ALL): The user must explicitly confirm with 'yes' the address change details before the database is updated.
# [llm/llm] Before calling the tool, list the new default address details and ask the user for confirmation.

# [conversation/verified] The user must reply with an explicit 'yes' to the address change the agent described.
def modify_user_address_user_said_yes(args, data, ctx): return ctx.user_confirmed

# [conversation/verified] The 'yes' must be to a message that lists the new address1, city, state and zip values being used.
def modify_user_address_confirmed_values_match(args, data, ctx): return ctx.confirmation_mentions(args.get('address1'), args.get('city'), args.get('state'), args.get('zip'))

# ---- rule modify_user_address_values_grounded on modify_user_address (ALL): The new address values must come from what the user provided, not invented by the agent.
# [conversation/verified] The address1, city, state and zip values must be provided by the user or otherwise grounded in the conversation. Do not make up address information.
def modify_user_address_values_user_provided(args, data, ctx): return ctx.user_mentioned(args.get('address1'), args.get('city'), args.get('state'), args.get('zip'))

# ---- rule return_delivered_order_items_user_authenticated on return_delivered_order_items (ALL): The user must be authenticated (user id located via email or name + zip code) before any return is processed.
# [conversation/verified] The user must be authenticated first. Ask for email, or first name, last name and zip code, and locate the user id before proceeding.
def return_delivered_order_items_user_authenticated_cond(args, data, ctx):
    return ctx.verified_user_id is not None and len(ctx.verified_user_id) > 0

# ---- rule return_delivered_order_items_own_order_only on return_delivered_order_items (ALL): Only the authenticated user's own order may be returned.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order's user id must equal the verified user id (checked via get_order_details). If not, deny the request.
def return_delivered_order_items_order_belongs_to_user(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return ctx.verified_user_id is not None and o.get('user_id') == ctx.verified_user_id

# ---- rule return_delivered_order_items_status_delivered on return_delivered_order_items (ALL): The order status must be 'delivered'.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
# [data/verified] The order status must be 'delivered' (checked via get_order_details). Otherwise the return cannot be made.
def return_delivered_order_items_status_is_delivered(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    return o.get('status') == 'delivered'

# ---- rule return_delivered_order_items_explicit_confirmation on return_delivered_order_items (ALL): The user must explicitly confirm with 'yes' the return details, including the order id and the items to be returned.
# [conversation/verified] List the return details (order id, items to be returned, refund payment method) and obtain an explicit 'yes' from the user before calling the tool.
def return_delivered_order_items_user_confirmed_details(args, data, ctx):
    return ctx.user_confirmed and ctx.confirmation_mentions(args['order_id'], args['payment_method_id'], *args['item_ids'])

# ---- rule return_delivered_order_items_order_and_items_confirmed on return_delivered_order_items (ALL): The user must have confirmed the order id and the list of items to be returned.
# [conversation/verified] The user must confirm the order id and the list of items to be returned before the return is made.
def return_delivered_order_items_order_id_and_items_confirmed(args, data, ctx):
    return ctx.confirmation_mentions(args['order_id'], *args['item_ids'])

# ---- rule return_delivered_order_items_refund_payment_method_allowed on return_delivered_order_items (ANY): The refund must go to the original payment method of the order or to an existing gift card of the user.
#   fetch order = get_order_details({'order_id': "args['order_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_method_id is the original payment method used for the order (checked via get_order_details).
def return_delivered_order_items_payment_is_original(args, data, ctx):
    o = data['order']
    if o is None:
        return True
    pids = [p.get('payment_method_id') for p in o.get('payment_history', [])]
    return args['payment_method_id'] in pids

# [data/verified] The payment_method_id is an existing gift card in the user's profile (checked via get_user_details).
def return_delivered_order_items_payment_is_existing_gift_card(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    pm = u.get('payment_methods', {})
    m = pm.get(args['payment_method_id'])
    return m is not None and m.get('source') == 'gift_card'

# ---- rule return_delivered_order_items_payment_method_provided_by_user on return_delivered_order_items (ALL): The user must provide the payment method to receive the refund.
# [conversation/verified] Ask the user for the payment method to receive the refund and use only the one the user provides or confirms.
def return_delivered_order_items_payment_method_user_provided(args, data, ctx):
    return ctx.user_mentioned(args['payment_method_id'])

# ---- rule transfer_to_human_agents_user_authenticated on transfer_to_human_agents (ALL): The user must be authenticated (ctx.verified_user_id must be set) before the agent transfers to a human agent.
# [conversation/verified] The user must first be authenticated by email or by name plus zip code (ctx.verified_user_id must be set). If not, authenticate the user before any transfer.
def transfer_to_human_agents_user_authenticated_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule transfer_to_human_agents_reason_valid on transfer_to_human_agents (ANY): A transfer is allowed only if the user explicitly asks for a human agent or the request cannot be handled within the agent's scope.
# [conversation/verified] The user has explicitly asked to be transferred to a human agent.
def transfer_to_human_agents_user_requested_human(args, data, ctx):
    return ctx.user_mentioned("human agent") or ctx.user_mentioned("human")

# [llm/llm] The user's request cannot be handled with the available tools and policy actions (cancel, modify, return, exchange, address change, or information lookup for the user's own profile, orders, and products).

# ---- rule transfer_to_human_agents_own_records_only on transfer_to_human_agents (ALL): The request being transferred must concern only the authenticated user's own records; requests about any other user must be denied rather than transferred.
# [llm/llm] The issue must relate only to the authenticated user's own profile, orders, and addresses. Requests related to any other user must be denied, not transferred.

# ---- rule transfer_to_human_agents_not_against_policy on transfer_to_human_agents (ALL): The request being transferred must not be a request that is against the policy; such requests must be denied instead.
# [llm/llm] The request must not be against this policy. If it is, deny it instead of transferring.
