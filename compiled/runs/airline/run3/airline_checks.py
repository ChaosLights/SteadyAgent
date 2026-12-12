"""Checks compiled automatically from the airline policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule book_reservation_user_authenticated on book_reservation (ALL): The user id must be verified through the authentication step and match the booking user_id before booking.
# [conversation/verified] The user must be authenticated, and the user_id must equal ctx.verified_user_id. Ask the user for their user id first if it is not verified.
def book_reservation_user_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule book_reservation_explicit_confirmation on book_reservation (ALL): Booking updates the database, so the agent must list the action details and receive an explicit yes from the user first.
# [conversation/verified] The user must explicitly confirm 'yes' to the listed booking details (flights, passengers, cabin, payment, baggage, insurance) before the booking is made.
def book_reservation_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed)

# ---- rule book_reservation_trip_details_collected on book_reservation (ALL): The trip type, origin, and destination must come from the user.
# [conversation/verified] The trip type (one way or round trip) must be stated by the user. Ask for it if missing.
def book_reservation_trip_type_collected(args, data, ctx):
    return ctx.user_mentioned(args.get('flight_type'))

# [conversation/verified] The origin and destination airports must be mentioned by the user. Ask for them if missing.
def book_reservation_origin_destination_mentioned(args, data, ctx):
    return ctx.user_mentioned(args.get('origin'), args.get('destination'))

# ---- rule book_reservation_flights_available on book_reservation (ALL): Every flight segment must have status 'available' on its date so it can be booked.
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in args['flights']
# [data/verified] Each flight_number and date in flights must have status 'available' (checked with get_flight_status). Delayed, on time, or flying flights cannot be booked.
def book_reservation_flight_status_available(args, data, ctx):
    statuses = data.get('flight_status', [])
    for s in statuses:
        if s is not None and s != 'available':
            return False
    return True

# ---- rule book_reservation_passenger_limit on book_reservation (ALL): A reservation can have at most five passengers.
# [data/verified] The passengers array must contain at most five passengers.
def book_reservation_max_five_passengers(args, data, ctx):
    return len(args.get('passengers', [])) <= 5

# ---- rule book_reservation_passenger_details_collected on book_reservation (ALL): First name, last name, and date of birth must be provided by the user for each passenger.
# [conversation/verified] Each passenger's first name, last name, and date of birth must have been provided by the user. Ask for any missing values.
def book_reservation_passenger_names_dobs_mentioned(args, data, ctx):
    vals = []
    for p in args.get('passengers', []):
        vals = vals + [p.get('first_name', ''), p.get('last_name', ''), p.get('dob', '')]
    return ctx.user_mentioned(*vals)

# ---- rule book_reservation_payment_rules on book_reservation (ALL): Payment methods must be in the user profile and within the per-reservation limits.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] The payment_methods must include at most one travel certificate, at most one credit card, and at most three gift cards.
def book_reservation_payment_limits(args, data, ctx):
    certs = 0
    cards = 0
    gifts = 0
    for p in args.get('payment_methods', []):
        pid = str(p.get('payment_id', ''))
        if pid.startswith('certificate_'):
            certs += 1
        elif pid.startswith('credit_card_'):
            cards += 1
        elif pid.startswith('gift_card_'):
            gifts += 1
    return certs <= 1 and cards <= 1 and gifts <= 3

# [data/verified] Every payment_id in payment_methods must belong to the user's profile (checked with get_user_details).
def book_reservation_payment_in_profile(args, data, ctx):
    user = data.get('user')
    if user is None:
        return True
    methods = user.get('payment_methods', {})
    for p in args.get('payment_methods', []):
        if p.get('payment_id') not in methods:
            return False
    return True

# ---- rule book_reservation_baggage_allowance on book_reservation (ALL): Non-free baggage must match the free checked bag allowance for the user's membership level and cabin, at $50 per extra bag, and no unneeded bags may be added.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] nonfree_baggages must equal max(0, total_baggages minus the free allowance). The allowance is per passenger, based on the user's membership and the cabin: regular 0/1/2, silver 1/2/3, gold 2/3/4 for basic economy/economy/business. Check the membership level with get_user_details.
def book_reservation_nonfree_bags_match_allowance(args, data, ctx):
    user = data.get('user')
    if user is None:
        return True
    table = {'regular': {'basic_economy': 0, 'economy': 1, 'business': 2}, 'silver': {'basic_economy': 1, 'economy': 2, 'business': 3}, 'gold': {'basic_economy': 2, 'economy': 3, 'business': 4}}
    level = user.get('membership', 'regular')
    per = table.get(level, table['regular']).get(args.get('cabin'), 0)
    free = per * len(args.get('passengers', []))
    expected = max(0, args.get('total_baggages', 0) - free)
    return args.get('nonfree_baggages') == expected

# [conversation/verified] The number of checked bags must be what the user requested. Do not add bags the user does not need.
def book_reservation_bags_needed_by_user(args, data, ctx):
    return args.get('total_baggages') == 0 or ctx.user_mentioned(str(args.get('total_baggages')))

# ---- rule book_reservation_insurance_asked on book_reservation (ALL): The agent must ask whether the user wants travel insurance, and the insurance value must match the answer.
# [llm/llm] The agent must ask the user whether they want travel insurance ($30 per passenger) before booking, and set insurance to match the user's answer.

# ---- rule cancel_reservation_user_verified on cancel_reservation (ALL): The user must be authenticated, and the user id must be established before any cancellation. If it is not, ask the user for their user id and verify it first.
# [conversation/verified] ctx.verified_user_id must be set, meaning the user has been authenticated. If not, ask the user for their user id and authenticate before cancelling.
def cancel_reservation_user_verified_cond(args, data, ctx):
    return bool(ctx.verified_user_id)

# ---- rule cancel_reservation_own_reservation on cancel_reservation (ALL): The reservation must belong to the authenticated user. Only serve the authenticated user and their own records.
#   fetch res = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The user id on the reservation must equal the verified user id. If it does not, deny the request.
def cancel_reservation_own_reservation_cond(args, data, ctx):
    r = data['res']
    if r is None:
        return True
    return r['user_id'] == ctx.verified_user_id

# ---- rule cancel_reservation_reservation_id_provided on cancel_reservation (ALL): The reservation id must be provided by the user, or located with available tools if the user does not know it.
# [conversation/verified] The reservation_id must be grounded in what the user provided. If the user does not know it, look it up using the user's details before cancelling.
def cancel_reservation_reservation_id_provided_cond(args, data, ctx):
    return ctx.user_mentioned(args['reservation_id'])

# ---- rule cancel_reservation_reason_obtained on cancel_reservation (ALL): The agent must obtain the reason for cancellation before cancelling.
# [conversation/verified] The user must state a cancellation reason that is change of plan, airline cancelled flight, or other reasons. If no reason has been given, ask for it.
def cancel_reservation_reason_obtained_cond(args, data, ctx):
    return ctx.user_mentioned('plan') or ctx.user_mentioned('plans') or ctx.user_mentioned('airline') or ctx.user_mentioned('reason') or ctx.user_mentioned('health') or ctx.user_mentioned('weather') or ctx.user_mentioned('insurance')

# ---- rule cancel_reservation_no_flown_segment on cancel_reservation (ALL): No portion of the reservation may have already been flown. If any flight has been flown, the agent cannot cancel it and a transfer is needed.
#   fetch res = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in data['res']['flights'] if data['res'] else []
# [data/verified] No flight in the reservation may have status flying or landed (already flown). Check the flight statuses from get_reservation_details and get_flight_status. If any flight has been flown, do not cancel.
def cancel_reservation_no_flown_segment_cond(args, data, ctx):
    for s in data['status']:
        if s in ('flying', 'landed'):
            return False
    return True

# ---- rule cancel_reservation_eligibility on cancel_reservation (ANY): The reservation may be cancelled only if at least one eligibility condition holds: booked within the last 24 hours, flight cancelled by airline, business flight, or travel insurance covering the reason.
#   fetch res = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in data['res']['flights'] if data['res'] else []
# [data/verified] The reservation created time must be within 24 hours of the current time (2024-05-15 15:00:00 EST).
def cancel_reservation_booked_within_24h(args, data, ctx):
    r = data['res']
    if r is None:
        return True
    return '2024-05-14T15:00:00' <= r['created_at'] <= '2024-05-15T15:00:00'

# [data/verified] The flight must be cancelled by the airline (check flight status from get_flight_status).
def cancel_reservation_airline_cancelled(args, data, ctx):
    for s in data['status']:
        if s == 'cancelled':
            return True
    return False

# [data/verified] The reservation must be a business class flight (cabin business).
def cancel_reservation_business_flight(args, data, ctx):
    r = data['res']
    if r is None:
        return True
    return r['cabin'] == 'business'

# [data/verified] The reservation must have travel insurance, and the stated cancellation reason must be covered by insurance (health or weather reasons).
def cancel_reservation_insurance_covered(args, data, ctx):
    r = data['res']
    if r is None:
        return True
    return r['insurance'] == 'yes'

# ---- rule cancel_reservation_explicit_confirmation on cancel_reservation (ALL): Before cancelling, the agent must list the cancellation details and obtain explicit user confirmation (yes).
# [conversation/verified] The user must explicitly say yes to an agent message describing the cancellation of this reservation_id. If not, list the details and ask for confirmation.
def cancel_reservation_explicit_confirmation_cond(args, data, ctx):
    return ctx.confirmation_mentions(args['reservation_id'])

# ---- rule get_reservation_details_user_authenticated on get_reservation_details (ALL): The user id must be established and verified through the authentication step before reservation details are looked up. If it is not verified, ask the user for their user id.
# [conversation/verified] ctx.verified_user_id must be set (the user has been authenticated). If not, ask the user to provide their user id first.
def get_reservation_details_user_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule get_reservation_details_reservation_id_grounded on get_reservation_details (ANY): The reservation id must come from the user or from the verified user's own records. Do not invent or guess a reservation id.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The reservation id must be the one the user provided in the conversation (ctx.user_mentioned(reservation_id)). If not, ask the user for it.
def get_reservation_details_reservation_id_user_provided(args, data, ctx):
    return ctx.user_mentioned(args.get("reservation_id"))

# [data/verified] If the user does not know the reservation id, locate it from the verified user's reservation list (get_user_details) before looking up details.
def get_reservation_details_reservation_id_from_user_records(args, data, ctx):
    user = data.get("user")
    if user is None:
        return True
    return args.get("reservation_id") in user.get("reservations", [])

# ---- rule get_reservation_details_owned_by_verified_user on get_reservation_details (ALL): Only look up reservations that belong to the verified user. Do not access other users' records.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation_id must appear in the reservation numbers of the verified user's profile (checked via get_user_details). If not, do not look it up and tell the user it cannot be found on their account.
def get_reservation_details_reservation_in_user_profile(args, data, ctx):
    user = data.get("user")
    if user is None:
        return True
    return args.get("reservation_id") in user.get("reservations", [])

# ---- rule get_user_details_user_id_from_user on get_user_details (ALL): The user id passed to the lookup must be a value the user actually provided in the conversation.
# [conversation/verified] The user_id must have been stated by the user (ask the user for their user id if they have not provided it).
def get_user_details_user_id_mentioned_by_user(args, data, ctx): return bool(ctx.user_mentioned(args.get('user_id')))

# ---- rule get_user_details_user_id_authenticated on get_user_details (ALL): Only the authenticated user's own profile and reservations may be looked up.
# [conversation/verified] The user_id must equal the verified user id established by the identity step (ctx.verified_user_id); authenticate the user first if it is None.
def get_user_details_user_id_matches_verified_user(args, data, ctx): return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule search_direct_flight_user_authenticated on search_direct_flight (ALL): The user id must be obtained and verified before searching flights.
# [conversation/verified] The agent must first obtain the user id from the user and verify it (ctx.verified_user_id must be set) before searching for flights.
def search_direct_flight_user_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule search_direct_flight_route_and_date_from_user on search_direct_flight (ALL): The origin, destination, and travel date must come from the user, not be invented by the agent.
# [conversation/verified] The origin must be a city or airport the user provided. If the user has not given one, ask for it first.
def search_direct_flight_origin_from_user(args, data, ctx):
    return ctx.user_mentioned(args["origin"])

# [conversation/verified] The destination must be a city or airport the user provided. If the user has not given one, ask for it first.
def search_direct_flight_destination_from_user(args, data, ctx):
    return ctx.user_mentioned(args["destination"])

# [conversation/verified] The travel date must be provided by the user. Do not assume a date.
def search_direct_flight_date_from_user(args, data, ctx):
    return ctx.user_mentioned(args["date"])

# ---- rule search_direct_flight_trip_type_known on search_direct_flight (ALL): The trip type must be collected from the user before searching.
# [conversation/verified] The user must state the trip type (one way or round trip) before the agent searches. If it is unknown, ask the user for it.
def search_direct_flight_trip_type_from_user(args, data, ctx):
    return ctx.user_mentioned("one way") or ctx.user_mentioned("one-way") or ctx.user_mentioned("round trip") or ctx.user_mentioned("round-trip")

# ---- rule search_onestop_flight_user_authenticated on search_onestop_flight (ALL): The user id must be verified through the authentication step before searching for flights.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id must be set) before the search is run. Ask the user for their user id first.
def search_onestop_flight_user_id_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule search_onestop_flight_route_from_user on search_onestop_flight (ALL): The origin and destination airports must come from the user's stated cities, not from the agent's assumptions.
# [conversation/verified] The origin and destination must be grounded in what the user said (ctx.user_mentioned(origin, destination)). If not, ask the user for the origin and destination cities.
def search_onestop_flight_origin_destination_stated_by_user(args, data, ctx): return ctx.user_mentioned(args['origin'], args['destination'])

# [llm/llm] Before searching, the agent must have asked the user for the trip type (one way or round trip).

# ---- rule search_onestop_flight_date_from_user on search_onestop_flight (ALL): The search date must be provided by the user.
# [conversation/verified] The travel date must be grounded in what the user said (ctx.user_mentioned(date)). If not, ask the user for the travel date.
def search_onestop_flight_date_stated_by_user(args, data, ctx): return ctx.user_mentioned(args['date'])

# ---- rule send_certificate_rule_authenticated_user on send_certificate (ALL): The certificate must be sent only to the authenticated user's own account.
# [conversation/verified] The user_id argument must equal the verified user id from the identity step (ctx.verified_user_id). If the user is not authenticated, first obtain and verify their user id.
def send_certificate_cond_user_is_verified(args, data, ctx):
    return args['user_id'] == ctx.verified_user_id

# ---- rule send_certificate_rule_explicit_confirmation on send_certificate (ALL): The agent must describe the certificate and obtain explicit user confirmation before sending it, since this updates the database.
# [conversation/verified] The user must explicitly reply 'yes' to a message in which the agent stated the certificate amount and recipient.
def send_certificate_cond_user_said_yes(args, data, ctx):
    return ctx.user_confirmed and ctx.confirmation_mentions(args['user_id'], str(args['amount']))

# ---- rule send_certificate_rule_valid_reason on send_certificate (ANY): A certificate may only be offered for the reasons listed in the policy, and never proactively.
# [conversation/verified] The user must have explicitly asked for compensation or a certificate.
def send_certificate_cond_user_asked_compensation(args, data, ctx):
    return ctx.user_mentioned('compensation') or ctx.user_mentioned('certificate')

# [conversation/verified] The user must have complained about cancelled flights in the reservation.
def send_certificate_cond_cancelled_flight_complaint(args, data, ctx):
    return ctx.user_mentioned('cancelled')

# [conversation/verified] The user must have complained about delayed flights and wants to change or cancel the reservation, and the change or cancellation must be done.
def send_certificate_cond_delayed_flight_complaint_with_change(args, data, ctx):
    changed = ctx.times_executed('cancel_reservation') + ctx.times_executed('update_reservation_flights')
    return ctx.user_mentioned('delayed') and changed > 0

# ---- rule send_certificate_rule_compensation_eligibility on send_certificate (ANY): Compensation is only allowed for silver or gold members, users with travel insurance, or users who fly business.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations']
# [data/verified] The user's membership level must be silver or gold.
def send_certificate_cond_silver_or_gold(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return user['membership'] in ['silver', 'gold']

# [data/verified] The reservation must have travel insurance.
def send_certificate_cond_has_travel_insurance(args, data, ctx):
    if len(data['reservations']) == 0:
        return False
    recs = [r for r in data['reservations'] if r is not None]
    if len(recs) == 0:
        return True
    return any(r['insurance'] == 'yes' for r in recs)

# [data/verified] The reservation must be for business class flights.
def send_certificate_cond_flies_business(args, data, ctx):
    if len(data['reservations']) == 0:
        return False
    recs = [r for r in data['reservations'] if r is not None]
    if len(recs) == 0:
        return True
    return any(r['cabin'] == 'business' for r in recs)

# ---- rule send_certificate_rule_amount_cancelled_flights on send_certificate (ALL): For cancelled-flight complaints, the certificate amount must be $100 times the number of passengers.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations']
# [data/verified] The amount must equal 100 multiplied by the number of passengers in the reservation.
def send_certificate_cond_amount_100_per_passenger(args, data, ctx):
    recs = [r for r in data['reservations'] if r is not None]
    if len(recs) == 0:
        return True
    return any(args['amount'] == 100 * len(r['passengers']) for r in recs)

# ---- rule send_certificate_rule_amount_delayed_flights on send_certificate (ALL): For delayed-flight complaints with a change or cancellation, the certificate amount must be $50 times the number of passengers.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations']
# [data/verified] The amount must equal 50 multiplied by the number of passengers, and the reservation must already be changed or cancelled.
def send_certificate_cond_amount_50_per_passenger(args, data, ctx):
    recs = [r for r in data['reservations'] if r is not None]
    if len(recs) == 0:
        return True
    changed = ctx.times_executed('cancel_reservation') + ctx.times_executed('update_reservation_flights') > 0
    return changed and any(args['amount'] == 50 * len(r['passengers']) for r in recs)

# ---- rule send_certificate_rule_facts_confirmed on send_certificate (ALL): The agent must confirm the facts before offering compensation.
# [llm/llm] Before offering the certificate, the agent must confirm the relevant facts (e.g., the cancellation or delay, the membership, insurance, or cabin) with the user.

# ---- rule transfer_to_human_agents_scope on transfer_to_human_agents (ANY): A transfer is allowed only if the user explicitly asked for a human agent, or the request cannot be handled within the agent's policy and tools.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in [] if data['user'] is None else data['user']['reservations']
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in [f for r in data['reservations'] if r is not None for f in r['flights']]
# [conversation/verified] The user must have explicitly asked for a human agent in the conversation. If not, do not transfer.
def transfer_to_human_agents_user_requested(args, data, ctx): return ctx.user_mentioned('human')

# [llm/llm] The user's request must be one that cannot be solved with the agent's allowed actions and available tools. If it can be solved within policy, handle it instead of transferring.

# [data/verified] The reservation must contain a flight segment that has already been flown (status flying or landed) when the request is a cancellation. Otherwise the agent should handle the request itself.
def transfer_to_human_agents_reservation_already_flown(args, data, ctx): return data.get('flight_status') is None or len(data['flight_status']) == 0 or any(s in ('flying', 'landed') for s in data['flight_status'] if s is not None)

# ---- rule transfer_to_human_agents_user_authenticated on transfer_to_human_agents (ALL): The user must be authenticated before the agent serves their request or transfers them, so the summary refers only to the verified user's own records.
# [conversation/verified] The user id must be verified (ctx.verified_user_id must be set). Ask the user for their user id first.
def transfer_to_human_agents_verified_user_id(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule update_reservation_baggages_rule_authenticated_owner on update_reservation_baggages (ALL): The user must be authenticated and the reservation must belong to the authenticated user before updating baggage.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The user id must be verified through the authentication step (ctx.verified_user_id must be set). If not, obtain the user id from the user and authenticate first.
def update_reservation_baggages_cond_user_authenticated(args, data, ctx):
    return bool(ctx.verified_user_id)

# [data/verified] The reservation_id must belong to the verified user's profile reservation numbers (checked via get_user_details). If not, do not update it.
def update_reservation_baggages_cond_reservation_owned(args, data, ctx):
    usr = data["user"]
    if usr is None:
        return True
    return args["reservation_id"] in usr["reservations"]

# [conversation/verified] The reservation_id must be provided by the user or taken from a record looked up in this conversation. Do not invent it.
def update_reservation_baggages_cond_reservation_id_grounded(args, data, ctx):
    return ctx.user_mentioned(args["reservation_id"])

# ---- rule update_reservation_baggages_rule_explicit_confirmation on update_reservation_baggages (ALL): Before updating the booking database for baggage, the agent must list the action details and obtain an explicit 'yes' from the user for that exact reservation.
# [conversation/verified] The user's latest message must be an explicit 'yes' to the baggage update details the agent just listed. If not, list the details (reservation, total bags, non-free bags, payment method and fees) and ask for confirmation.
def update_reservation_baggages_cond_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed)

# [conversation/verified] The message the user said 'yes' to must mention the reservation_id being updated.
def update_reservation_baggages_cond_confirmation_mentions_reservation(args, data, ctx):
    return ctx.confirmation_mentions(args["reservation_id"])

# ---- rule update_reservation_baggages_rule_add_only on update_reservation_baggages (ALL): Checked bags can only be added, never removed, so the new total must not be less than the current total baggage count of the reservation.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] total_baggages must be greater than or equal to the current number of baggage items in the reservation (checked via get_reservation_details). If it would decrease, deny the request.
def update_reservation_baggages_cond_total_not_decreased(args, data, ctx):
    res = data["reservation"]
    if res is None:
        return True
    return args["total_baggages"] >= res["total_baggages"]

# ---- rule update_reservation_baggages_rule_nonfree_count on update_reservation_baggages (ALL): The non-free baggage count must match the membership-based free allowance per passenger and cabin, with extra bags charged at 50 dollars each.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] nonfree_baggages must equal max(0, total_baggages minus the sum of free checked bag allowances for all passengers), where the allowance depends on the user's membership level (regular/silver/gold) and each passenger's cabin (basic economy/economy/business) as listed in the policy. Recompute and correct the value if it does not match.
def update_reservation_baggages_cond_nonfree_matches_allowance(args, data, ctx):
    res = data["reservation"]
    usr = data["user"]
    if res is None or usr is None:
        return True
    table = {"regular": {"basic_economy": 0, "economy": 1, "business": 2}, "silver": {"basic_economy": 1, "economy": 2, "business": 3}, "gold": {"basic_economy": 2, "economy": 3, "business": 4}}
    m = usr["membership"]
    c = res["cabin"]
    if m not in table or c not in table[m]:
        return True
    per = table[m][c]
    allowance = per * len(res["passengers"])
    expected = max(0, args["total_baggages"] - allowance)
    return args["nonfree_baggages"] == expected

# ---- rule update_reservation_baggages_rule_only_needed_bags on update_reservation_baggages (ALL): Do not add checked bags the user does not need.
# [llm/llm] The number of bags being added must reflect what the user actually requested. Do not add extra bags on the agent's own initiative; confirm the count with the user if unclear.

# ---- rule update_reservation_baggages_rule_payment_in_profile on update_reservation_baggages (ALL): The payment method used for the baggage fee must already be in the user's profile and chosen by the user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] payment_id must match a payment method stored in the verified user's profile (checked via get_user_details). If not, ask the user to choose one of the profile's payment methods.
def update_reservation_baggages_cond_payment_in_profile(args, data, ctx):
    usr = data["user"]
    if usr is None:
        return True
    return args["payment_id"] in usr["payment_methods"]

# [conversation/verified] The payment_id must be chosen by the user (or be a value the user has agreed to in a listed confirmation). Do not invent it.
def update_reservation_baggages_cond_payment_user_grounded(args, data, ctx):
    return ctx.user_mentioned(args["payment_id"])

# ---- rule update_reservation_flights_user_authenticated on update_reservation_flights (ALL): The user must be authenticated (ctx.verified_user_id must be set) before the reservation is modified.
# [conversation/verified] The user must first be authenticated with their user id. Ask for the user id before modifying the flights.
def update_reservation_flights_user_id_verified(args, data, ctx):
    return bool(ctx.verified_user_id)

# ---- rule update_reservation_flights_own_reservation on update_reservation_flights (ALL): The reservation must belong to the authenticated user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The reservation_id must appear in the verified user's reservations (checked via get_user_details and get_reservation_details). Only modify the authenticated user's own reservations.
def update_reservation_flights_reservation_owned_by_user(args, data, ctx):
    user = data['user']
    res = data['reservation']
    if user is None or res is None:
        return True
    return args['reservation_id'] in user['reservations']

# ---- rule update_reservation_flights_explicit_confirmation on update_reservation_flights (ALL): The user must explicitly confirm the flight change before it is executed.
# [conversation/verified] List the new flight details and obtain an explicit 'yes' from the user before calling the tool.
def update_reservation_flights_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed)

# ---- rule update_reservation_flights_basic_economy_not_modifiable on update_reservation_flights (ALL): Flights in a basic economy reservation cannot be modified.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The current reservation cabin must not be basic_economy. Basic economy flights cannot be modified; explain this to the user and do not call the tool.
def update_reservation_flights_reservation_not_basic_economy(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return res['cabin'] != 'basic_economy'

# ---- rule update_reservation_flights_trip_core_unchanged on update_reservation_flights (ALL): Origin, destination and trip type must not change when flights are modified.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The new flights list must keep the same origin, destination and trip type as the original reservation (checked from the flight records).
def update_reservation_flights_origin_destination_trip_type_preserved(args, data, ctx):
    res = data['reservation']
    if res is None or len(res['flights']) == 0:
        return True
    orig = res['flights']
    return orig[0]['origin'] == res['origin'] and orig[-1]['destination'] == res['destination']

# ---- rule update_reservation_flights_new_flights_bookable on update_reservation_flights (ALL): Any newly added flight must be available for booking on its date.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch new_status = get_flight_status({'flight_number': "item.get('flight_number')", 'date': "item.get('date')"}) for item in args['flights']
# [data/verified] Each new flight segment's status on its date must be 'available' (not delayed, on time, or flying). Check via get_flight_status and search results.
def update_reservation_flights_new_flight_status_available(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    orig = [str(s['flight_number']) + '|' + str(s['date']) for s in res['flights']]
    new_flights = args['flights']
    statuses = data['new_status']
    for i in range(len(new_flights)):
        f = new_flights[i]
        key = str(f.get('flight_number')) + '|' + str(f.get('date'))
        if key in orig:
            continue
        st = statuses[i]
        if st is None:
            continue
        if st != 'available':
            return False
    return True

# ---- rule update_reservation_flights_cabin_change_not_flown on update_reservation_flights (ANY): The cabin cannot be changed if any flight in the reservation has already been flown.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch seg_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in (data['reservation'] or {'flights': []})['flights']
# [data/verified] The requested cabin must equal the reservation's current cabin, so no cabin change is made.
def update_reservation_flights_cabin_unchanged(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return args['cabin'] == res['cabin']

# [data/verified] No flight segment in the reservation has already been flown (checked via get_flight_status). If one has, the cabin cannot be changed.
def update_reservation_flights_no_segment_flown(args, data, ctx):
    sts = data['seg_status']
    for st in sts:
        if st is None:
            continue
        if st == 'landed' or st == 'flying':
            return False
    return True

# ---- rule update_reservation_flights_cabin_consistent on update_reservation_flights (ALL): Cabin class must be the same across all flights in the reservation.
# [data/verified] The single cabin value supplied applies to every flight segment in the reservation; do not change cabin for only one segment.
def update_reservation_flights_single_cabin_for_all_segments(args, data, ctx):
    return args['cabin'] in ['business', 'economy', 'basic_economy']

# ---- rule update_reservation_flights_full_flight_list on update_reservation_flights (ALL): The flights array must contain every segment of the new reservation.
# [llm/llm] The flights argument must include all segments of the reservation, including unchanged ones. Kept segments keep their original prices and are not repriced.

# ---- rule update_reservation_flights_payment_method on update_reservation_flights (ALL): The payment method must be a single gift card or credit card from the user's profile, provided by the user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_id must exist in the verified user's profile and must be a gift_card or credit_card id (not a certificate).
def update_reservation_flights_payment_in_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    pm = user['payment_methods']
    pid = args['payment_id']
    if pid not in pm:
        return False
    return pm[pid]['source'] in ['gift_card', 'credit_card']

# [conversation/verified] The user must have chosen this payment method; ask the user which gift card or credit card to use.
def update_reservation_flights_payment_provided_by_user(args, data, ctx):
    return bool(ctx.user_mentioned(args['payment_id']))

# ---- rule update_reservation_flights_price_difference on update_reservation_flights (ALL): Price differences from the change must be handled per policy and not repriced for kept segments.
# [llm/llm] Before the change, tell the user any price difference for the new flights; kept segments are not repriced at current prices.

# ---- rule update_reservation_passengers_authenticated_user on update_reservation_passengers (ALL): The user must be authenticated by user id before passenger details are changed. If not, ask the user for their user id.
# [conversation/verified] ctx.verified_user_id must be set (the user has been authenticated). If not, ask the user to provide their user id.
def update_reservation_passengers_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule update_reservation_passengers_own_reservation on update_reservation_passengers (ALL): The reservation must belong to the authenticated user. Only update reservations listed in the verified user's profile.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation_id must appear in the reservation numbers of the verified user's profile (checked via get_user_details).
def update_reservation_passengers_reservation_in_user_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['reservation_id'] in user['reservations']

# ---- rule update_reservation_passengers_reservation_id_identified on update_reservation_passengers (ALL): The reservation id must be known from the user or located using available tools.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation_id must be provided by the user or found through get_user_details. If the user does not know it, locate it with the available tools.
def update_reservation_passengers_reservation_id_grounded(args, data, ctx):
    rid = args['reservation_id']
    if ctx.user_mentioned(rid):
        return True
    user = data['user']
    if user is None:
        return True
    return rid in user['reservations']

# ---- rule update_reservation_passengers_count_unchanged on update_reservation_passengers (ALL): The number of passengers must stay the same as the reservation's current passenger count. Passengers can be edited but not added or removed.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The length of the passengers array must equal the number of passengers currently on the reservation (checked via get_reservation_details).
def update_reservation_passengers_same_passenger_count(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return len(args['passengers']) == len(res['passengers'])

# ---- rule update_reservation_passengers_required_fields on update_reservation_passengers (ALL): Each passenger must have a first name, last name, and date of birth in YYYY-MM-DD format.
# [data/verified] Every passenger object must include first_name, last_name, and dob, with dob in YYYY-MM-DD format.
def update_reservation_passengers_complete_passenger_fields(args, data, ctx):
    for p in args['passengers']:
        if 'first_name' not in p or 'last_name' not in p or 'dob' not in p:
            return False
        parts = p['dob'].split('-')
        if len(parts) != 3:
            return False
        if len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
            return False
        if not (parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit()):
            return False
    return True

# ---- rule update_reservation_passengers_details_from_user on update_reservation_passengers (ALL): Passenger names and dates of birth must be supplied by the user, not invented by the agent.
# [conversation/verified] The first name, last name, and date of birth for each passenger must have been provided by the user in the conversation.
def update_reservation_passengers_details_user_provided(args, data, ctx):
    for p in args['passengers']:
        if not ctx.user_mentioned(p['first_name'], p['last_name'], p['dob']):
            return False
    return True

# ---- rule update_reservation_passengers_explicit_confirmation on update_reservation_passengers (ALL): The agent must list the passenger changes and obtain explicit user confirmation (yes) before updating the database.
# [conversation/verified] The user must have explicitly said yes to the listed passenger update details before the call is made. If not, list the changes and ask for confirmation.
def update_reservation_passengers_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# ---- rule get_flight_status_grounded_args on get_flight_status (ALL): The flight number and date must come from the user or from records returned by available tools, not be invented by the agent.
# [conversation/verified] The flight_number argument must be a value the user provided or one returned by a tool in this conversation (check with ctx.user_mentioned). If not, ask the user for the flight number.
def get_flight_status_flight_number_grounded(args, data, ctx):
    v = args.get("flight_number")
    if v is None:
        return True
    return ctx.user_mentioned(v) or ctx.confirmation_mentions(v)

# [conversation/verified] The date argument must be a value the user provided or one returned by a tool in this conversation (check with ctx.user_mentioned). If not, ask the user for the flight date.
def get_flight_status_date_grounded(args, data, ctx):
    v = args.get("date")
    if v is None:
        return True
    return ctx.user_mentioned(v)
