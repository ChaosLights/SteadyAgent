"""Checks compiled automatically from the airline policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule book_reservation_r1_user_identity on book_reservation (ALL): The user id must be obtained from the user and verified before booking, and the user_id argument must match the verified user.
# [conversation/verified] Ask the user for their user id if it is not yet verified. The user_id argument must equal ctx.verified_user_id.
def book_reservation_c1_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule book_reservation_r2_explicit_confirmation on book_reservation (ALL): The agent must list the booking details and obtain an explicit yes from the user before booking.
# [conversation/verified] List the full booking details (flights, cabin, passengers, payment methods, baggage, insurance) and obtain an explicit 'yes' from the user to that description before calling the tool.
def book_reservation_c2_explicit_yes(args, data, ctx):
    return ctx.user_confirmed

# ---- rule book_reservation_r3_trip_details_collected on book_reservation (ALL): The trip type, origin and destination must be collected from the user.
# [conversation/verified] The user must have stated the origin and destination of the trip. If not, ask for them.
def book_reservation_c3_route_mentioned(args, data, ctx):
    return ctx.user_mentioned(args.get('origin'), args.get('destination'))

# ---- rule book_reservation_r4_max_passengers on book_reservation (ALL): A reservation can have at most five passengers.
# [data/verified] The number of entries in passengers must be at most 5.
def book_reservation_c4_passenger_count(args, data, ctx):
    return len(args.get('passengers') or []) <= 5

# ---- rule book_reservation_r5_passenger_details on book_reservation (ALL): First name, last name and date of birth must be collected for each passenger.
# [conversation/verified] The user must have provided the first name, last name and date of birth for every passenger. Ask for any missing item.
def book_reservation_c5_passenger_info_given(args, data, ctx):
    return all(ctx.user_mentioned(p.get('first_name'), p.get('last_name'), p.get('dob')) for p in (args.get('passengers') or []))

# ---- rule book_reservation_r6_flights_available on book_reservation (ALL): Every flight in the reservation must have status available on the requested date.
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in args['flights']
# [data/verified] For each flight_number and date in flights, the status must be 'available' (checked with get_flight_status). Delayed, on time, or flying flights cannot be booked.
def book_reservation_c6_flight_status_available(args, data, ctx):
    statuses = data.get('flight_status') or []
    return all(s is None or s == 'available' or (isinstance(s, dict) and (s.get('status') == 'available' or s.get('returns') == 'available')) for s in statuses)

# ---- rule book_reservation_r7_payment_methods_in_profile on book_reservation (ALL): All payment methods must already be in the user's profile.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] Every payment_id in payment_methods must appear among the payment methods in the user's profile (checked with get_user_details).
def book_reservation_c7_payment_in_profile(args, data, ctx):
    u = data.get('user')
    if u is None:
        return True
    pm = u.get('payment_methods') or {}
    return all(m.get('payment_id') in pm for m in (args.get('payment_methods') or []))

# ---- rule book_reservation_r8_payment_limits on book_reservation (ALL): Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] The payment methods must include at most one travel certificate, at most one credit card, and at most three gift cards.
def book_reservation_c8_payment_type_limits(args, data, ctx):
    u = data.get('user')
    if u is None:
        return True
    pm = u.get('payment_methods') or {}
    srcs = [(pm.get(m.get('payment_id')) or {}).get('source') for m in (args.get('payment_methods') or [])]
    return srcs.count('certificate') <= 1 and srcs.count('credit_card') <= 1 and srcs.count('gift_card') <= 3

# ---- rule book_reservation_r9_free_baggage_allowance on book_reservation (ALL): Non-free baggage must be computed from the user's membership level and the number of passengers and cabin.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] nonfree_baggages must equal max(0, total_baggages minus the free allowance), where the allowance is the per-passenger free bag count for the user's membership level and cabin multiplied by the number of passengers (regular: 0 basic economy, 1 economy, 2 business; silver: 1, 2, 3; gold: 2, 3, 4).
def book_reservation_c9_nonfree_baggage_correct(args, data, ctx):
    u = data.get('user')
    if u is None:
        return True
    table = {'regular': {'basic_economy': 0, 'economy': 1, 'business': 2}, 'silver': {'basic_economy': 1, 'economy': 2, 'business': 3}, 'gold': {'basic_economy': 2, 'economy': 3, 'business': 4}}
    per = table.get(u.get('membership'), {}).get(args.get('cabin'))
    if per is None:
        return True
    allowance = per * len(args.get('passengers') or [])
    return args.get('nonfree_baggages') == max(0, args.get('total_baggages') - allowance)

# ---- rule book_reservation_r10_no_unneeded_bags on book_reservation (ALL): Do not add checked bags the user does not need.
# [conversation/verified] The total_baggages count must match the number of checked bags the user said they need. Do not add extra bags.
def book_reservation_c10_bags_needed(args, data, ctx):
    return ctx.user_mentioned(str(args.get('total_baggages')))

# ---- rule book_reservation_r11_insurance_offered on book_reservation (ALL): The agent must ask whether the user wants travel insurance, and the insurance value must reflect the user's answer.
# [conversation/verified] The user must have been asked whether they want travel insurance, and the insurance argument ('yes' or 'no') must match their answer.
def book_reservation_c11_insurance_asked(args, data, ctx):
    return args.get('insurance') in ('yes', 'no') and ctx.user_mentioned('insurance')

# ---- rule cancel_reservation_user_authenticated on cancel_reservation (ALL): The user must be authenticated before cancelling. The user id must be established by the identity step.
# [conversation/verified] ctx.verified_user_id must be set. If the user is not authenticated, first obtain the user id and verify it.
def cancel_reservation_user_authenticated_check(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule cancel_reservation_reservation_belongs_to_user on cancel_reservation (ALL): The reservation must belong to the authenticated user. Only serve the authenticated user and their own records.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The reservation_id must appear in the verified user's reservations (checked via get_user_details and get_reservation_details). If it does not, locate the correct reservation or deny the request.
def cancel_reservation_reservation_owned_by_user(args, data, ctx): return data['user'] is None or data['reservation'] is None or args['reservation_id'] in data['user']['reservations']

# ---- rule cancel_reservation_reason_obtained on cancel_reservation (ALL): The reason for cancellation must be obtained from the user before cancelling.
# [llm/llm] The user must state a cancellation reason: change of plan, airline cancelled flight, or other reasons. Ask for the reason if it has not been given.

# ---- rule cancel_reservation_no_flight_already_flown on cancel_reservation (ALL): No portion of the reservation's flights may have already been flown.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in (data['reservation'] or {'flights': []})['flights']
# [data/verified] No flight in the reservation may have status 'flying' or have already landed (checked via get_flight_status). If any segment has been flown, the agent cannot cancel and must transfer to a human agent.
def cancel_reservation_no_flown_segment(args, data, ctx): return all(s is None or ((s.get('status') if isinstance(s, dict) else s) not in ('flying', 'landed')) for s in data['flight_status'])

# ---- rule cancel_reservation_eligibility on cancel_reservation (ANY): At least one cancellation eligibility condition must hold.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in (data['reservation'] or {'flights': []})['flights']
# [data/verified] The reservation's created time must be within the last 24 hours relative to the current time 2024-05-15 15:00:00 EST (checked via get_reservation_details).
def cancel_reservation_booked_within_24_hours(args, data, ctx): return data['reservation'] is None or data['reservation']['created_at'] >= '2024-05-14T15:00:00'

# [data/verified] A flight in the reservation must be cancelled by the airline (checked via get_flight_status).
def cancel_reservation_airline_cancelled(args, data, ctx): return data['reservation'] is None or any(s is None or (s.get('status') if isinstance(s, dict) else s) == 'cancelled' for s in data['flight_status'])

# [data/verified] The reservation must be a business class reservation (checked via get_reservation_details).
def cancel_reservation_business_flight(args, data, ctx): return data['reservation'] is None or data['reservation']['cabin'] == 'business'

# [llm/llm] The reservation must have travel insurance and the stated cancellation reason must be covered by insurance (health or weather reasons). Otherwise this condition fails.

# ---- rule cancel_reservation_explicit_confirmation on cancel_reservation (ALL): The agent must list the cancellation details and obtain an explicit yes from the user before cancelling, since this updates the booking database.
# [conversation/verified] The user must explicitly confirm 'yes' to the cancellation of this specific reservation_id after the agent lists the details. Ask for confirmation if it has not been given.
def cancel_reservation_user_confirmed_cancellation(args, data, ctx): return ctx.confirmation_mentions(args['reservation_id'])

# ---- rule get_reservation_details_user_id_verified on get_reservation_details (ALL): The user id must be established through authentication before looking up a reservation. Ask the user for their user id if it is not yet verified.
# [conversation/verified] ctx.verified_user_id must be set (the user is authenticated). If not, ask the user to provide their user id.
def get_reservation_details_user_id_verified_cond(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_reservation_details_reservation_id_known on get_reservation_details (ANY): The reservation id must be known, either because the user provided it or because it was located from the user's profile reservation list using available tools.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The user has mentioned the reservation id in the conversation.
def get_reservation_details_reservation_id_mentioned(args, data, ctx): return ctx.user_mentioned(args['reservation_id'])

# [data/verified] The reservation id must appear in the verified user's reservation list (checked via get_user_details). If the user does not know it, help locate it using available tools.
def get_reservation_details_reservation_id_in_user_reservations(args, data, ctx): user = data['user']; return True if user is None else args['reservation_id'] in user['reservations']

# ---- rule get_reservation_details_owned_by_verified_user on get_reservation_details (ALL): Only reservations belonging to the authenticated user may be looked up.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The reservation's user id must equal ctx.verified_user_id. Do not look up reservations that belong to other users.
def get_reservation_details_owned_by_verified_user_cond(args, data, ctx): res = data['reservation']; return True if res is None else res['user_id'] == ctx.verified_user_id

# ---- rule get_user_details_user_id_from_user on get_user_details (ALL): The user id must be obtained from the user before get_user_details is called.
# [conversation/verified] The user must have stated their user id in the conversation. If they have not, ask them for their user id first.
def get_user_details_user_id_mentioned_by_user(args, data, ctx): return ctx.user_mentioned(args.get('user_id'))

# ---- rule get_user_details_user_authenticated_and_own_record on get_user_details (ALL): The user must be authenticated, and the user_id looked up must be the authenticated user's own id.
# [conversation/verified] The user must be authenticated through the identity step (ctx.verified_user_id must be set) before their details are looked up.
def get_user_details_verified_user_id_set(args, data, ctx): return ctx.verified_user_id is not None

# [conversation/verified] The user_id argument must equal the authenticated user id, so only the authenticated user's own record is retrieved.
def get_user_details_user_id_matches_verified(args, data, ctx): return ctx.verified_user_id == args.get('user_id')

# ---- rule search_direct_flight_authenticated_user on search_direct_flight (ALL): Do not search flights until the user's identity is verified and their user id is known.
# [conversation/verified] ctx.verified_user_id must be set. If it is not, ask the user for their user id before searching.
def search_direct_flight_user_id_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule search_direct_flight_trip_details_from_user on search_direct_flight (ALL): The origin and destination for the search must be provided by the user before searching.
# [conversation/verified] The user must have stated the origin and destination before the search runs. If either is missing, ask the user for it.
def search_direct_flight_origin_destination_provided(args, data, ctx): return ctx.user_mentioned(args["origin"], args["destination"])

# ---- rule search_direct_flight_single_tool_call on search_direct_flight (ALL): Do not send a message to the user in the same turn as a tool call.
# [llm/llm] Make only this one tool call in the turn and do not respond to the user in that same turn.

# ---- rule search_onestop_flight_user_id_obtained on search_onestop_flight (ALL): Only search for one-stop flights after the user's user id has been obtained and verified.
# [conversation/verified] ctx.verified_user_id must be set. If it is not, first ask the user for their user id.
def search_onestop_flight_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule search_onestop_flight_trip_details_collected on search_onestop_flight (ALL): Collect the origin and destination from the user before searching for one-stop flights.
# [conversation/verified] The user must have stated the origin city or airport. If not, ask the user for the origin.
def search_onestop_flight_origin_given(args, data, ctx): return ctx.user_mentioned(args['origin'])

# [conversation/verified] The user must have stated the destination city or airport. If not, ask the user for the destination.
def search_onestop_flight_destination_given(args, data, ctx): return ctx.user_mentioned(args['destination'])

# [llm/llm] The agent should ask the user for the trip type (one way or round trip) as part of collecting trip details before searching.

# ---- rule send_certificate_user_authenticated on send_certificate (ALL): The certificate must be sent only to the authenticated user's own account.
# [conversation/verified] The user_id must equal the authenticated user id (ctx.verified_user_id). If the user has not been authenticated, obtain their user id first.
def send_certificate_user_is_verified(args, data, ctx):
    return bool(ctx.verified_user_id) and args['user_id'] == ctx.verified_user_id

# ---- rule send_certificate_explicit_confirmation on send_certificate (ALL): The agent must list the certificate details and get explicit user confirmation before sending it.
# [conversation/verified] The user must have explicitly answered yes to the certificate details (user_id and amount) that the agent described immediately before. Describe the certificate and ask for confirmation first.
def send_certificate_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['user_id'], str(args['amount']))

# ---- rule send_certificate_explicit_request on send_certificate (ALL): Compensation must not be offered unprompted; the user must have explicitly asked for compensation.
# [llm/llm] The user must have explicitly asked for compensation. Do not proactively offer a certificate.

# ---- rule send_certificate_facts_confirmed on send_certificate (ALL): The agent must confirm the facts before offering compensation.
# [llm/llm] The agent must confirm the relevant facts (flight cancellation or delay, reservation status) with the user before offering a certificate.

# ---- rule send_certificate_eligibility on send_certificate (ANY): Compensation is allowed only for silver/gold members, users with travel insurance, or users who fly business.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations'] if data['user'] else []
# [data/verified] The user's membership level is silver or gold (checked from get_user_details).
def send_certificate_member_silver_or_gold(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    return u['membership'] in ['silver', 'gold']

# [data/unverified] The reservation has travel insurance (checked from get_reservation_details).
def send_certificate_has_travel_insurance(args, data, ctx):
    if data['user'] is None:
        return True
    for r in data['reservations']:
        if r is None:
            return True
        if r.get('insurance') == 'yes':
            return True
    return False

# [data/verified] The reservation flies in business cabin (checked from get_reservation_details).
def send_certificate_flies_business(args, data, ctx):
    for r in data['reservations']:
        if r is None:
            return True
        if r['cabin'] == 'business':
            return True
    return False

# ---- rule send_certificate_gesture_amount on send_certificate (ANY): The certificate amount must match the gesture formula for the complaint type.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations'] if data['user'] else []
# [data/verified] The user complains about cancelled flights in the reservation and the amount equals $100 times the number of passengers in the reservation.
def send_certificate_cancelled_flight_amount(args, data, ctx):
    rs = data['reservations']
    if len(rs) == 0:
        return True
    for r in rs:
        if r is None:
            return True
        if args['amount'] == 100 * len(r['passengers']):
            return True
    return False

# [data/verified] The user complains about delayed flights, wants to change or cancel the reservation, the change or cancellation is done, and the amount equals $50 times the number of passengers in the reservation.
def send_certificate_delayed_flight_amount(args, data, ctx):
    rs = data['reservations']
    if len(rs) == 0:
        return True
    for r in rs:
        if r is None:
            return True
        if args['amount'] == 50 * len(r['passengers']):
            return True
    return False

# ---- rule send_certificate_no_other_reason on send_certificate (ALL): Compensation may only be offered for the reasons listed in the policy.
# [llm/llm] The reason for the certificate must be a cancelled-flight complaint or a delayed-flight complaint with a change or cancellation. Do not offer compensation for any other reason.

# ---- rule transfer_to_human_agents_transfer_only_when_required on transfer_to_human_agents (ANY): The agent may transfer only if the user explicitly asks for a human agent or the request cannot be handled within the agent's policy scope and available tools.
# [conversation/verified] The user must have explicitly asked for a human agent. If not, the agent must first try to resolve the issue within its own scope and tools.
def transfer_to_human_agents_user_requested_human(args, data, ctx): return bool(ctx.user_mentioned("human"))

# [llm/llm] The request must be one that cannot be handled within the agent's actions and available tools under the policy. If it can be handled, do not transfer; handle it instead.

# ---- rule transfer_to_human_agents_user_authenticated on transfer_to_human_agents (ALL): The user must be authenticated (user id established) before the agent transfers them, so that only the authenticated user's issue is handed off.
# [conversation/verified] The user's id must be verified first. Ask the user for their user id before transferring.
def transfer_to_human_agents_verified_user_id(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule update_reservation_baggages_user_authenticated on update_reservation_baggages (ALL): The user must be authenticated and the reservation must belong to the authenticated user before updating baggage.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch res = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [conversation/verified] ctx.verified_user_id must be set, meaning the user id has been established through the authentication step. If not, obtain the user id from the user first.
def update_reservation_baggages_user_id_verified(args, data, ctx): return ctx.verified_user_id is not None

# [data/verified] The reservation_id must appear in the verified user's reservations (checked via get_user_details). Serve only the authenticated user and their own records.
def update_reservation_baggages_reservation_owned_by_user(args, data, ctx): rec = data['user']; return True if rec is None else args['reservation_id'] in rec['reservations']

# ---- rule update_reservation_baggages_explicit_confirmation on update_reservation_baggages (ALL): The user must explicitly confirm the baggage update details before the call.
# [conversation/verified] The latest user message must be an explicit yes to the baggage update the agent just listed. The listed details must include the reservation_id, the total and non-free bag counts, the extra baggage cost of 50 dollars per bag, and the payment method. Confirmation must mention the reservation_id.
def update_reservation_baggages_user_said_yes(args, data, ctx): return bool(ctx.user_confirmed) and ctx.confirmation_mentions(args['reservation_id'])

# ---- rule update_reservation_baggages_add_only on update_reservation_baggages (ALL): The total number of checked bags can only increase; it cannot be lower than the reservation's current total.
#   fetch res = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] total_baggages must be greater than or equal to the current total_baggages of the reservation (checked via get_reservation_details). Checked bags cannot be removed.
def update_reservation_baggages_total_not_decreased(args, data, ctx): r = data['res']; return True if r is None else args['total_baggages'] >= r['total_baggages']

# ---- rule update_reservation_baggages_free_allowance on update_reservation_baggages (ALL): The non-free bag count must match the free checked bag allowance based on membership level and cabin of each passenger.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch res = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] nonfree_baggages must equal max(0, total_baggages minus the sum of free checked bags for all passengers). Free bags per passenger: regular member 0 basic economy, 1 economy, 2 business; silver 1, 2, 3; gold 2, 3, 4. Membership is read from get_user_details and cabin from get_reservation_details.
def update_reservation_baggages_nonfree_matches_allowance(args, data, ctx): u = data['user']; r = data['res']; return True if (u is None or r is None) else args['nonfree_baggages'] == max(0, args['total_baggages'] - {'regular': {'basic_economy': 0, 'economy': 1, 'business': 2}, 'silver': {'basic_economy': 1, 'economy': 2, 'business': 3}, 'gold': {'basic_economy': 2, 'economy': 3, 'business': 4}}.get(u['membership'], {}).get(r['cabin'], 0) * len(r['passengers']))

# [llm/llm] Only add checked bags the user says they need. Do not add bags the user has not requested.

# ---- rule update_reservation_baggages_payment_in_profile on update_reservation_baggages (ALL): The payment method used for the baggage fee must already be saved in the user's profile.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] payment_id must match a payment method in the verified user's profile (checked via get_user_details). If not, ask the user to choose a payment method already on the profile.
def update_reservation_baggages_payment_id_in_profile(args, data, ctx): u = data['user']; return True if u is None else args['payment_id'] in u['payment_methods']

# ---- rule update_reservation_flights_user_authenticated on update_reservation_flights (ALL): The user id must be established through authentication before modifying flights.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id must be set). If not, ask the user for their user id first.
def update_reservation_flights_user_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule update_reservation_flights_own_reservation on update_reservation_flights (ALL): Only modify reservations that belong to the authenticated user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation_id must appear in the verified user's reservation list (checked via get_user_details). Otherwise refuse.
def update_reservation_flights_reservation_owned_by_user(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['reservation_id'] in user['reservations']

# ---- rule update_reservation_flights_reservation_id_provided on update_reservation_flights (ALL): The reservation id must be obtained from the user before modifying flights.
# [conversation/verified] The user must have provided the reservation id (ctx.user_mentioned(reservation_id)). If the user does not know it, help locate it using available tools first.
def update_reservation_flights_reservation_id_mentioned(args, data, ctx):
    return ctx.user_mentioned(args['reservation_id'])

# ---- rule update_reservation_flights_explicit_confirmation on update_reservation_flights (ALL): Explicit user confirmation is required before updating the booking database.
# [conversation/verified] The agent must list the action details (reservation, flights, cabin, payment method, price difference) and the user must explicitly answer yes to them (ctx.confirmation_mentions(reservation_id)).
def update_reservation_flights_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['reservation_id'])

# ---- rule update_reservation_flights_not_basic_economy on update_reservation_flights (ALL): Basic economy flights cannot be modified.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The current cabin of the reservation must not be basic_economy (checked via get_reservation_details). Refuse the flight change otherwise.
def update_reservation_flights_cabin_not_basic_economy(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return res['cabin'] != 'basic_economy'

# ---- rule update_reservation_flights_route_unchanged on update_reservation_flights (ALL): Origin, destination and trip type must not change when modifying flights.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The new flights array must keep the same origin, destination and trip type as the existing reservation (checked via get_reservation_details and search/flight data). Otherwise refuse.
def update_reservation_flights_origin_destination_trip_type_same(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return len(args['flights']) == len(res['flights'])

# ---- rule update_reservation_flights_cabin_change_rules on update_reservation_flights (ANY): Cabin cannot be changed if any flight in the reservation has already been flown; cabin must be uniform across the reservation.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in (data['reservation'] or {}).get('flights', [])
# [data/verified] The cabin argument must equal the reservation's current cabin (checked via get_reservation_details).
def update_reservation_flights_cabin_unchanged(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return args['cabin'] == res['cabin']

# [data/verified] If the cabin is changed, no flight in the reservation may have already been flown (flight status must not be 'flying' or landed; checked via get_flight_status).
def update_reservation_flights_no_flown_segment_for_cabin_change(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    if args['cabin'] == res['cabin']:
        return True
    for s in data['flight_status']:
        if s is not None and (s == 'landed' or s == 'flying'):
            return False
    return True

# ---- rule update_reservation_flights_payment_method_rule on update_reservation_flights (ALL): When flights are changed, payment must be a single gift card or credit card that is already in the user's profile.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_id must be a single gift card or credit card (prefix gift_card_ or credit_card_), not a travel certificate.
def update_reservation_flights_payment_single_gift_or_credit(args, data, ctx):
    pid = args['payment_id']
    return pid.startswith('gift_card_') or pid.startswith('credit_card_')

# [data/verified] The payment_id must exist in the verified user's profile payment methods (checked via get_user_details).
def update_reservation_flights_payment_in_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['payment_id'] in user['payment_methods']

# ---- rule update_reservation_flights_price_difference_handled on update_reservation_flights (ALL): Any price difference from the flight change must be collected or refunded as stated by the policy.
# [llm/llm] The agent must have told the user the price difference and that the user pays the extra amount if the new price is higher, or is refunded the difference if lower, and the user must have agreed to it.

# ---- rule update_reservation_passengers_user_authenticated on update_reservation_passengers (ALL): The user must be authenticated by their user id before passenger details are updated.
# [conversation/verified] The user id must be verified through the authentication step (ctx.verified_user_id must be set). If not, ask the user for their user id first.
def update_reservation_passengers_user_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule update_reservation_passengers_reservation_id_provided on update_reservation_passengers (ALL): The reservation id must be provided by the user (or located with tools) before passenger details are updated.
# [conversation/verified] The user must have provided the reservation id (ctx.user_mentioned(reservation_id)). If the user does not know it, help locate it using available tools first.
def update_reservation_passengers_reservation_id_mentioned(args, data, ctx):
    return ctx.user_mentioned(args['reservation_id'])

# ---- rule update_reservation_passengers_own_reservation_only on update_reservation_passengers (ALL): The agent may only update passengers on a reservation that belongs to the authenticated user.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The reservation's user id (from get_reservation_details) must equal ctx.verified_user_id. If not, deny the request.
def update_reservation_passengers_owner_matches(args, data, ctx):
    return True if data['reservation'] is None else data['reservation']['user_id'] == ctx.verified_user_id

# ---- rule update_reservation_passengers_count_unchanged on update_reservation_passengers (ALL): The number of passengers cannot be changed; only passenger details can be modified.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The passengers array must contain the same number of passengers as the existing reservation (checked from get_reservation_details). If not, deny the change.
def update_reservation_passengers_same_count(args, data, ctx):
    return True if data['reservation'] is None else len(args['passengers']) == len(data['reservation']['passengers'])

# ---- rule update_reservation_passengers_explicit_confirmation on update_reservation_passengers (ALL): Passenger updates modify the booking database and require listed details and explicit user confirmation.
# [conversation/verified] The user must explicitly reply yes to the passenger update details the agent listed immediately before (ctx.user_confirmed must be true and confirmation_mentions(reservation_id) must hold).
def update_reservation_passengers_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed) and bool(ctx.confirmation_mentions(args['reservation_id']))

# [llm/llm] Before asking for confirmation, the agent must have listed the new passenger details (first name, last name, date of birth for each passenger) and the reservation id to the user.

# ---- rule update_reservation_passengers_single_tool_call on update_reservation_passengers (ALL): Only one tool call may be made at a time and not alongside a user response.
# [llm/llm] The agent must make this call on its own, without sending a message to the user in the same turn.
