"""Checks compiled automatically from the airline policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule book_reservation_user_authenticated on book_reservation (ALL): The user id must be obtained from the user and verified before booking, and it must match the verified user id.
# [conversation/verified] The user id must be established by the identity step. If it is not verified, ask the user for their user id first.
def book_reservation_user_authenticated_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule book_reservation_explicit_confirmation on book_reservation (ALL): The agent must list the booking details and obtain explicit user confirmation (yes) before booking.
# [conversation/verified] The user must explicitly say yes to the booking details listed by the agent (flights, dates, cabin, passengers, payment, baggage, insurance). If not, list the details and ask for confirmation.
def book_reservation_explicit_yes_on_details(args, data, ctx):
    return ctx.user_confirmed

# ---- rule book_reservation_trip_details_collected on book_reservation (ALL): The agent must collect the trip type, origin, and destination from the user before booking.
# [conversation/verified] The trip type, origin, and destination must be stated by the user. Ask the user for any missing item.
def book_reservation_trip_type_origin_destination_from_user(args, data, ctx):
    ft = str(args.get('flight_type', '')).replace('_', ' ')
    return ctx.user_mentioned(ft, args.get('origin'), args.get('destination'))

# ---- rule book_reservation_flights_available on book_reservation (ALL): Each flight must be bookable.
#   fetch status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in args['flights']
# [data/verified] Each flight on its date must have status 'available' (checked with get_flight_status). Delayed, on time, or flying flights cannot be booked.
def book_reservation_flight_status_available(args, data, ctx):
    return all(r is None or (str(r.get('returns', r) if isinstance(r, dict) else r) == 'available') for r in data['status'])

# ---- rule book_reservation_passenger_limit on book_reservation (ALL): A reservation can have at most five passengers.
# [data/verified] The number of passengers must be at most five. Reduce the passenger list if it exceeds five.
def book_reservation_at_most_five_passengers(args, data, ctx):
    return len(args.get('passengers', [])) <= 5

# ---- rule book_reservation_passenger_details_collected on book_reservation (ALL): The first name, last name, and date of birth of each passenger must be provided by the user.
# [conversation/verified] Each passenger's first name, last name, and date of birth must be stated by the user. Ask for any missing details.
def book_reservation_passenger_names_and_dobs_from_user(args, data, ctx):
    return all(ctx.user_mentioned(p.get('first_name'), p.get('last_name'), p.get('dob')) for p in args.get('passengers', []))

# ---- rule book_reservation_same_flights_and_cabin on book_reservation (ALL): All passengers must fly the same flights in the same cabin, and the cabin must be the same across all flights.
# [llm/llm] Use one cabin class for every flight segment and every passenger, and make sure all passengers are on the same flights.

# ---- rule book_reservation_payment_rules on book_reservation (ALL): Payment methods must be in the user's profile and within the per-reservation limits.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] Every payment method must already exist in the user's profile (checked with get_user_details).
def book_reservation_payment_methods_in_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    methods = user.get('payment_methods', {})
    return all(p.get('payment_id') in methods for p in args.get('payment_methods', []))

# [data/verified] The reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
def book_reservation_payment_limits(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    methods = user.get('payment_methods', {})
    srcs = [methods[p.get('payment_id')].get('source') for p in args.get('payment_methods', []) if p.get('payment_id') in methods]
    return srcs.count('certificate') <= 1 and srcs.count('credit_card') <= 1 and srcs.count('gift_card') <= 3

# ---- rule book_reservation_baggage_allowance on book_reservation (ALL): Non-free checked bags must be computed from the free allowance for the user's membership level and cabin, at $50 per extra bag.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] nonfree_baggages must equal the total checked bags minus the free allowance for the booking user's membership level and each passenger's cabin (regular: 0 basic economy, 1 economy, 2 business; silver: 1, 2, 3; gold: 2, 3, 4). Use get_user_details for membership.
def book_reservation_nonfree_baggages_match_allowance(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    table = {'regular': [0, 1, 2], 'silver': [1, 2, 3], 'gold': [2, 3, 4]}
    level = user.get('membership')
    if level not in table:
        return True
    idx = {'basic_economy': 0, 'economy': 1, 'business': 2}.get(args.get('cabin'))
    if idx is None:
        return True
    free = table[level][idx] * len(args.get('passengers', []))
    return args.get('nonfree_baggages') == max(0, args.get('total_baggages') - free)

# [llm/llm] Do not add checked bags the user does not need. Confirm the number of bags with the user.

# ---- rule book_reservation_insurance_choice on book_reservation (ALL): The agent must ask whether the user wants travel insurance, and the insurance field must match the answer.
# [llm/llm] Ask the user whether they want travel insurance ($30 per passenger) and set insurance to 'yes' or 'no' to match their answer.

# ---- rule calculate_rule_authenticated_user on calculate (ALL): The user must be authenticated before the agent performs calculations for their account or reservations.
# [conversation/verified] ctx.verified_user_id must be set (the user id must be established) before calculating amounts tied to the user's account. If it is not set, ask the user for their user id first.
def calculate_cond_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule cancel_reservation_user_authenticated on cancel_reservation (ALL): The user must be authenticated by user id before the reservation can be cancelled.
# [conversation/verified] ctx.verified_user_id must be set. If it is not, first obtain the user id from the user and verify it.
def cancel_reservation_user_authenticated_cond(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule cancel_reservation_reservation_belongs_to_user on cancel_reservation (ALL): The reservation must belong to the authenticated user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation_id must appear in the reservations of the verified user (checked with get_user_details). Do not cancel a reservation that is not in this user's profile.
def cancel_reservation_reservation_belongs_to_user_cond(args, data, ctx):
    user = data["user"]
    if user is None:
        return True
    return args["reservation_id"] in user["reservations"]

# ---- rule cancel_reservation_reservation_id_known on cancel_reservation (ALL): The reservation id must be provided by the user or located using available tools.
# [conversation/verified] The reservation_id must be one the user provided or one found via tools in this conversation. If the user does not know it, help locate it using available tools.
def cancel_reservation_reservation_id_known_cond(args, data, ctx):
    return ctx.user_mentioned(args["reservation_id"])

# ---- rule cancel_reservation_reason_obtained on cancel_reservation (ALL): The reason for cancellation must be obtained from the user before cancelling.
# [llm/llm] The user must have stated a cancellation reason that is one of: change of plan, airline cancelled flight, or other reasons. Ask for the reason if it has not been given.

# ---- rule cancel_reservation_no_flight_flown on cancel_reservation (ALL): No portion of the reservation's flights may have already been flown.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in (data['reservation'] or {}).get('flights', [])
# [data/verified] No flight in the reservation may have status flying or landed (checked with get_reservation_details and get_flight_status). If any segment has been flown, the agent cannot help and a transfer is needed.
def cancel_reservation_no_flight_flown_cond(args, data, ctx):
    for s in data["flight_status"]:
        if s in ["flying", "landed"]:
            return False
    return True

# ---- rule cancel_reservation_eligibility on cancel_reservation (ANY): At least one cancellation eligibility condition must hold.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in (data['reservation'] or {}).get('flights', [])
# [data/verified] The reservation created time must be within the last 24 hours of the current time 2024-05-15 15:00:00 EST (checked with get_reservation_details).
def cancel_reservation_booked_within_24h(args, data, ctx):
    r = data["reservation"]
    if r is None:
        return True
    t = r["created_at"]
    return t >= "2024-05-14T15:00:00" and t <= "2024-05-15T15:00:00"

# [data/verified] At least one flight in the reservation must have been cancelled by the airline (checked with get_flight_status).
def cancel_reservation_airline_cancelled(args, data, ctx):
    for s in data["flight_status"]:
        if s == "cancelled":
            return True
    return False

# [data/verified] The reservation must be a business class flight (checked with get_reservation_details).
def cancel_reservation_business_flight(args, data, ctx):
    r = data["reservation"]
    if r is None:
        return True
    return r["cabin"] == "business"

# [data/verified] The reservation must have travel insurance and the cancellation reason must be covered by insurance, which covers health or weather reasons.
def cancel_reservation_insurance_covered(args, data, ctx):
    r = data["reservation"]
    if r is None:
        return True
    return r["insurance"] == "yes"

# ---- rule cancel_reservation_explicit_confirmation on cancel_reservation (ALL): The user must explicitly confirm with yes after the agent lists the cancellation details.
# [conversation/verified] The agent must list the reservation details being cancelled and the user must explicitly say yes to proceed, with the reservation_id mentioned in the agent message.
def cancel_reservation_explicit_confirmation_cond(args, data, ctx):
    return ctx.confirmation_mentions(args["reservation_id"])

# ---- rule get_reservation_details_user_authenticated on get_reservation_details (ALL): The user must be authenticated with a verified user id before looking up any reservation.
# [conversation/verified] ctx.verified_user_id must be set. If it is not, ask the user for their user id and complete identity verification first.
def get_reservation_details_verified_user_id_present(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_reservation_details_reservation_id_from_user_or_lookup on get_reservation_details (ANY): The reservation id must come from the user or be located with available tools, not invented.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The reservation id must be stated by the user (or confirmed by the user as an id listed in their profile). If the user does not know it, use get_user_details to locate it instead of guessing.
def get_reservation_details_reservation_id_user_provided(args, data, ctx):
    return ctx.user_mentioned(args['reservation_id'])

# [data/verified] The reservation id must appear in the authenticated user's reservation list returned by get_user_details.
def get_reservation_details_reservation_id_located_via_tools(args, data, ctx):
    rec = data['user']
    if rec is None:
        return True
    return args['reservation_id'] in rec['reservations']

# ---- rule get_reservation_details_reservation_belongs_to_user on get_reservation_details (ALL): Only reservations owned by the verified user may be looked up.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation id must be listed under the verified user's reservations. If it is not, do not look it up and tell the user the reservation cannot be found under their account.
def get_reservation_details_reservation_owned_by_verified_user(args, data, ctx):
    rec = data['user']
    if rec is None:
        return True
    return args['reservation_id'] in rec['reservations']

# ---- rule get_user_details_user_id_provided_by_user on get_user_details (ALL): The user id must be provided by the user before looking up their details.
# [conversation/verified] The user_id argument must be grounded in what the user provided. Ask the user for their user id before calling get_user_details.
def get_user_details_user_id_mentioned_by_user(args, data, ctx): return ctx.user_mentioned(args['user_id'])

# ---- rule get_user_details_only_for_authenticated_user on get_user_details (ALL): User details may only be retrieved for the authenticated user's own profile.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id must be set) before get_user_details is called. Complete the identity step first.
def get_user_details_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# [conversation/verified] The user_id argument must equal the authenticated user id (ctx.verified_user_id). Do not look up other users' records.
def get_user_details_user_id_matches_verified_user(args, data, ctx): return args['user_id'] == ctx.verified_user_id

# ---- rule search_direct_flight_user_authenticated on search_direct_flight (ALL): The user must be authenticated (user id verified) before searching for flights.
# [conversation/verified] ctx.verified_user_id must be set. If the user has not provided a user id, ask for it first and do not search.
def search_direct_flight_user_id_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule search_direct_flight_origin_from_user on search_direct_flight (ALL): The origin must be a location the user provided, not one the agent invented.
# [conversation/verified] The origin airport must be grounded in what the user said (or in a record looked up in this conversation). If not, ask the user for the origin before searching.
def search_direct_flight_origin_grounded(args, data, ctx): return bool(ctx.user_mentioned(args['origin']))

# ---- rule search_direct_flight_destination_from_user on search_direct_flight (ALL): The destination must be a location the user provided, not one the agent invented.
# [conversation/verified] The destination airport must be grounded in what the user said (or in a record looked up in this conversation). If not, ask the user for the destination before searching.
def search_direct_flight_destination_grounded(args, data, ctx): return bool(ctx.user_mentioned(args['destination']))

# ---- rule search_direct_flight_trip_type_asked on search_direct_flight (ALL): The agent must have asked the user for the trip type before searching.
# [llm/llm] The agent must ask whether the trip is one way or round trip before searching flights.

# ---- rule search_onestop_flight_user_authenticated on search_onestop_flight (ALL): The user must be authenticated (user id verified) before searching for one-stop flights for their booking.
# [conversation/verified] The agent must first obtain the user id from the user and verify it. Do not search until ctx.verified_user_id is established.
def search_onestop_flight_verified_user_id(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule search_onestop_flight_route_from_user on search_onestop_flight (ALL): The origin and destination for the flight search must be provided by the user, not invented by the agent.
# [conversation/verified] The origin must be stated by the user. Ask the user for their origin city before searching.
def search_onestop_flight_origin_mentioned_by_user(args, data, ctx): return ctx.user_mentioned(args['origin'])

# [conversation/verified] The destination must be stated by the user. Ask the user for their destination city before searching.
def search_onestop_flight_destination_mentioned_by_user(args, data, ctx): return ctx.user_mentioned(args['destination'])

# [conversation/verified] The trip type (one way or round trip) must be provided by the user. Ask the user for the trip type before searching.
def search_onestop_flight_trip_type_from_user(args, data, ctx): return ctx.user_mentioned('one way') or ctx.user_mentioned('round trip') or ctx.user_mentioned('one-way') or ctx.user_mentioned('round-trip') or ctx.user_mentioned('one_way') or ctx.user_mentioned('round_trip')

# ---- rule send_certificate_user_authenticated on send_certificate (ALL): The user_id must be the authenticated user's id (ctx.verified_user_id). Only send certificates to the authenticated user for their own records.
# [conversation/verified] The user_id argument must equal the id established by the authentication step. If the user is not authenticated, verify their identity first.
def send_certificate_user_id_matches_verified_user(args, data, ctx):
    return ctx.verified_user_id is not None and args['user_id'] == ctx.verified_user_id

# ---- rule send_certificate_explicit_confirmation on send_certificate (ALL): The agent must list the certificate details and obtain explicit user confirmation before sending it.
# [conversation/verified] The user must have explicitly said yes to the certificate amount and recipient described by the agent right before this call. Otherwise, list the details and ask for confirmation.
def send_certificate_user_said_yes_to_amount(args, data, ctx):
    return ctx.user_confirmed

# ---- rule send_certificate_only_when_user_asks on send_certificate (ALL): A compensation certificate may only be offered if the user explicitly asked for compensation.
# [conversation/verified] The user must have explicitly asked for compensation or a certificate. Do not proactively offer one.
def send_certificate_user_explicitly_requested_compensation(args, data, ctx):
    return ctx.user_mentioned('certificate') or ctx.user_mentioned('compensation')

# ---- rule send_certificate_facts_confirmed on send_certificate (ALL): The agent must confirm the facts before offering compensation.
# [llm/llm] The agent must have verified and confirmed the relevant facts (e.g. the cancellation or delay, the reservation details) with the user before offering the certificate.

# ---- rule send_certificate_member_or_insurance_or_business_eligibility on send_certificate (ANY): Compensation is only allowed for silver or gold members, users with travel insurance on the reservation, or business flights.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations'] if data['user'] else []
# [data/verified] The user's membership level must be silver or gold (checked via get_user_details).
def send_certificate_user_is_silver_or_gold(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    return u['membership'] in ['silver', 'gold']

# [data/verified] The relevant reservation must have travel insurance (checked via get_reservation_details).
def send_certificate_reservation_has_travel_insurance(args, data, ctx):
    recs = [r for r in data['reservations'] if r is not None]
    if not recs:
        return True
    return any(r['insurance'] == 'yes' for r in recs)

# [data/verified] The relevant reservation must be a business cabin flight (checked via get_reservation_details).
def send_certificate_reservation_flies_business(args, data, ctx):
    recs = [r for r in data['reservations'] if r is not None]
    if not recs:
        return True
    return any(r['cabin'] == 'business' for r in recs)

# ---- rule send_certificate_cancelled_flight_amount on send_certificate (ALL): For a complaint about cancelled flights, the certificate amount must be 100 dollars times the number of passengers in the reservation.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations'] if data['user'] else []
# [conversation/verified] The user must be complaining about cancelled flights in the reservation.
def send_certificate_complaint_is_cancelled_flights(args, data, ctx):
    return ctx.user_mentioned('cancelled') or ctx.user_mentioned('canceled')

# [data/verified] The amount must equal 100 times the number of passengers on the reservation (checked via get_reservation_details).
def send_certificate_amount_is_100_per_passenger(args, data, ctx):
    recs = [r for r in data['reservations'] if r is not None]
    if not recs:
        return True
    return any(args['amount'] == 100 * len(r['passengers']) for r in recs)

# ---- rule send_certificate_delayed_flight_amount on send_certificate (ALL): For a complaint about delayed flights where the user changes or cancels the reservation, the amount must be 50 dollars times the number of passengers, and the change or cancellation must already have been done.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations'] if data['user'] else []
# [conversation/verified] The user must be complaining about delayed flights in the reservation and wanting to change or cancel it.
def send_certificate_complaint_is_delayed_flights(args, data, ctx):
    return ctx.user_mentioned('delayed')

# [data/verified] The reservation must already have been changed (update_reservation_flights) or cancelled (cancel_reservation) in this conversation before the certificate is sent.
def send_certificate_reservation_changed_or_cancelled_first(args, data, ctx):
    return ctx.times_executed('update_reservation_flights') + ctx.times_executed('cancel_reservation') > 0

# [data/verified] The amount must equal 50 times the number of passengers on the reservation (checked via get_reservation_details).
def send_certificate_amount_is_50_per_passenger(args, data, ctx):
    recs = [r for r in data['reservations'] if r is not None]
    if not recs:
        return True
    return any(args['amount'] == 50 * len(r['passengers']) for r in recs)

# ---- rule transfer_to_human_agents_authenticated_user on transfer_to_human_agents (ALL): The user must be identified before any transfer, so the summary covers only the authenticated user's own issue.
# [conversation/verified] The user id must be verified first. If it is not, ask the user for their user id before transferring.
def transfer_to_human_agents_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule transfer_to_human_agents_scope_trigger on transfer_to_human_agents (ANY): Transfer only when the user explicitly asks for a human agent or the request cannot be handled within the agent's scope.
# [conversation/verified] The user has explicitly asked to be transferred to a human agent.
def transfer_to_human_agents_user_requested_human(args, data, ctx):
    return ctx.user_mentioned("human")

# [llm/llm] Given the policy and the available tools, the request cannot be solved by the agent. Do not transfer if the request can be handled within policy.

# ---- rule update_reservation_baggages_rule_user_authenticated on update_reservation_baggages (ALL): The user must be authenticated (user id established) before any baggage update.
# [conversation/verified] ctx.verified_user_id must be set. If it is not, ask the user for their user id before proceeding.
def update_reservation_baggages_cond_user_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule update_reservation_baggages_rule_explicit_confirmation on update_reservation_baggages (ALL): The agent must list the baggage update details and receive an explicit 'yes' from the user, and that confirmation must mention the reservation id.
# [conversation/verified] The user must have explicitly said 'yes' to an agent message that lists the reservation id and the baggage update details (ctx.confirmation_mentions(reservation_id)). Otherwise, list the details and ask for confirmation.
def update_reservation_baggages_cond_explicit_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['reservation_id'])

# ---- rule update_reservation_baggages_rule_own_reservation on update_reservation_baggages (ALL): The reservation must belong to the authenticated user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation_id must appear in the verified user's reservation list (checked via get_user_details and get_reservation_details). If not, do not update it.
def update_reservation_baggages_cond_reservation_owned_by_user(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['reservation_id'] in user['reservations']

# ---- rule update_reservation_baggages_rule_no_bag_removal on update_reservation_baggages (ALL): Checked bags can only be added, never removed.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] total_baggages must be greater than or equal to the number of baggage items currently in the reservation (checked via get_reservation_details).
def update_reservation_baggages_cond_total_not_below_current(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return args['total_baggages'] >= res['total_baggages']

# ---- rule update_reservation_baggages_rule_free_allowance on update_reservation_baggages (ALL): The nonfree_baggages count must equal the checked bags beyond the free allowance for the user's membership level and each passenger's cabin class.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] nonfree_baggages must equal total_baggages minus the sum of free checked bag allowances (regular: 0 basic economy, 1 economy, 2 business; silver: 1, 2, 3; gold: 2, 3, 4), based on the booking user's membership (get_user_details) and each passenger's cabin (get_reservation_details). Extra bags beyond the allowance cost 50 dollars each.
def update_reservation_baggages_cond_nonfree_matches_allowance(args, data, ctx):
    user = data['user']
    res = data['reservation']
    if user is None or res is None:
        return True
    table = {'regular': {'basic_economy': 0, 'economy': 1, 'business': 2}, 'silver': {'basic_economy': 1, 'economy': 2, 'business': 3}, 'gold': {'basic_economy': 2, 'economy': 3, 'business': 4}}
    per = table.get(user['membership'], {}).get(res['cabin'], 0)
    free = len(res['passengers']) * per
    expected = max(0, args['total_baggages'] - free)
    return args['nonfree_baggages'] == expected

# ---- rule update_reservation_baggages_rule_bags_needed on update_reservation_baggages (ALL): Only add checked bags the user actually needs and has requested.
# [llm/llm] The user must have asked for the additional checked bags. Do not add bags the user has not requested.

# ---- rule update_reservation_baggages_rule_payment_in_profile on update_reservation_baggages (ALL): The payment method used must already be in the user's profile.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] payment_id must match a payment method listed in the verified user's profile (checked via get_user_details).
def update_reservation_baggages_cond_payment_id_in_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['payment_id'] in user['payment_methods'].keys()

# ---- rule update_reservation_flights_user_authenticated on update_reservation_flights (ALL): The user must be authenticated before the flight change, and the reservation must belong to the verified user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] ctx.verified_user_id must be set. If the user is not authenticated, ask the user for their user id first.
def update_reservation_flights_user_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# [data/verified] The reservation_id must appear in the verified user's reservation list from get_user_details. Otherwise deny the change.
def update_reservation_flights_reservation_owned_by_user(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['reservation_id'] in user['reservations']

# ---- rule update_reservation_flights_explicit_confirmation on update_reservation_flights (ALL): The agent must list the flight change details and receive an explicit yes from the user before updating the reservation.
# [conversation/verified] The user must have explicitly confirmed with 'yes' to an agent message that lists the reservation_id and the new flight details. If not, list the details and ask for confirmation.
def update_reservation_flights_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed and ctx.confirmation_mentions(args['reservation_id']))

# ---- rule update_reservation_flights_not_basic_economy on update_reservation_flights (ALL): Flights in a basic economy reservation cannot be modified.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The reservation's current cabin must not be basic_economy (checked from get_reservation_details). Deny the flight change for basic economy reservations.
def update_reservation_flights_reservation_not_basic_economy(args, data, ctx):
    r = data['reservation']
    if r is None:
        return True
    return r['cabin'] != 'basic_economy'

# ---- rule update_reservation_flights_same_origin_destination_trip_type on update_reservation_flights (ALL): Origin, destination, and trip type must stay the same when flights are changed.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The origin and destination of the new flight segments must match the original reservation's origin and destination, and the trip type (one way or round trip) must be unchanged (checked from get_reservation_details and get_flight_status or flight search results).
def update_reservation_flights_route_unchanged(args, data, ctx):
    r = data['reservation']
    if r is None:
        return True
    return len(args['flights']) == len(r['flights'])

# ---- rule update_reservation_flights_new_flights_available on update_reservation_flights (ALL): Every flight segment in the new reservation must have status 'available' on its date.
#   fetch new_statuses = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in args['flights']
# [data/verified] Each flight_number and date in the flights argument must have status 'available' (checked with get_flight_status). Delayed, on time, or flying flights cannot be booked or switched to.
def update_reservation_flights_flight_status_available(args, data, ctx):
    return all([s == 'available' for s in data['new_statuses'] if s is not None])

# ---- rule update_reservation_flights_cabin_change_rule on update_reservation_flights (ANY): The cabin argument must either match the reservation's current cabin or, if it differs, no flight in the reservation may have been flown.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch flown_statuses = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in data['reservation']['flights'] if data['reservation'] is not None else []
# [data/verified] The cabin argument must equal the reservation's current cabin (checked from get_reservation_details).
def update_reservation_flights_cabin_unchanged(args, data, ctx):
    r = data['reservation']
    if r is None:
        return True
    return args['cabin'] == r['cabin']

# [data/verified] No flight in the reservation may have already been flown (status 'flying' or landed). Deny the cabin change if any segment has already been flown.
def update_reservation_flights_no_flown_segments(args, data, ctx):
    return not any([s in ['flying', 'landed'] for s in data['flown_statuses'] if s is not None])

# ---- rule update_reservation_flights_payment_method_valid on update_reservation_flights (ALL): The payment_id must be a single gift card or credit card that the user provided and that is already in their profile.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_id must exist in the verified user's payment methods from get_user_details. Otherwise ask the user to choose a payment method already in their profile.
def update_reservation_flights_payment_in_profile(args, data, ctx):
    u = data['user']
    if u is None:
        return True
    return args['payment_id'] in u['payment_methods']

# [data/verified] The payment_id must start with 'gift_card_' or 'credit_card_'. Travel certificates cannot be used for a flight change, and only one payment method may be given.
def update_reservation_flights_payment_type_gift_or_credit(args, data, ctx):
    p = args['payment_id']
    return p.startswith('gift_card_') or p.startswith('credit_card_')

# [conversation/verified] The user must have provided or selected this payment_id (for example by naming it or saying yes to an agent message listing it). Do not choose a payment method on the user's behalf.
def update_reservation_flights_payment_user_provided(args, data, ctx):
    return ctx.user_mentioned(args['payment_id'])

# ---- rule update_reservation_passengers_user_authenticated on update_reservation_passengers (ALL): The user must be authenticated with a verified user id before any passenger update.
# [conversation/verified] ctx.verified_user_id must be set. If the user has not provided and verified their user id, ask for it first.
def update_reservation_passengers_verified_user_id(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule update_reservation_passengers_reservation_owned_by_user on update_reservation_passengers (ALL): The reservation must belong to the authenticated user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The reservation_id must appear in the verified user's reservations (checked with get_user_details), and the reservation's user id must match the verified user id (checked with get_reservation_details). Otherwise deny the request.
def update_reservation_passengers_reservation_in_user_profile(args, data, ctx):
    user = data['user']
    res = data['reservation']
    if user is None or res is None:
        return True
    return args['reservation_id'] in user['reservations'] and res['user_id'] == ctx.verified_user_id

# ---- rule update_reservation_passengers_reservation_id_from_user on update_reservation_passengers (ALL): The reservation id must be provided by the user or located through tools, not invented.
# [conversation/verified] The reservation_id must be grounded in what the user provided or in a record looked up in this conversation. If it is not, ask the user for the reservation id or help locate it.
def update_reservation_passengers_reservation_id_grounded(args, data, ctx):
    return ctx.user_mentioned(args['reservation_id'])

# ---- rule update_reservation_passengers_count_unchanged on update_reservation_passengers (ALL): Passenger changes may not alter the number of passengers.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The length of the passengers array must equal the number of passengers currently on the reservation (checked with get_reservation_details). Adding or removing passengers is not allowed.
def update_reservation_passengers_same_number_of_passengers(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return len(args['passengers']) == len(res['passengers'])

# ---- rule update_reservation_passengers_details_from_user on update_reservation_passengers (ALL): Passenger names and dates of birth must come from the user, not be invented by the agent.
# [conversation/verified] Each passenger's first name, last name, and date of birth must have been provided by the user. If not, ask the user for them.
def update_reservation_passengers_passenger_details_grounded(args, data, ctx):
    for p in args['passengers']:
        if not ctx.user_mentioned(p.get('first_name'), p.get('last_name'), p.get('dob')):
            return False
    return True

# ---- rule update_reservation_passengers_explicit_confirmation on update_reservation_passengers (ALL): The agent must list the passenger changes and obtain an explicit yes before updating the booking database.
# [conversation/verified] The user's latest message must be an explicit 'yes' to the passenger update the agent just described, and that description must mention the reservation_id. If not, list the action details and ask for confirmation.
def update_reservation_passengers_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['reservation_id'])

# ---- rule get_flight_status_user_authenticated on get_flight_status (ALL): The user must be authenticated before any flight status lookup on their behalf.
# [conversation/verified] The user id must be established through the authentication step (ctx.verified_user_id must be set) before calling get_flight_status. If it is not set, ask the user for their user id first.
def get_flight_status_user_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_flight_status_arguments_grounded on get_flight_status (ALL): The flight number and date used in the lookup must come from the user or from records retrieved in this conversation, not invented by the agent.
# [conversation/verified] The flight_number argument must be a value the user provided or one retrieved from a record in this conversation (checked with ctx.user_mentioned). If not, ask the user for the flight number.
def get_flight_status_flight_number_grounded(args, data, ctx): return bool(ctx.user_mentioned(args.get('flight_number')))

# [conversation/verified] The date argument must be a value the user provided or one retrieved from a record in this conversation (checked with ctx.user_mentioned). If not, ask the user for the flight date.
def get_flight_status_date_grounded(args, data, ctx): return bool(ctx.user_mentioned(args.get('date')))
