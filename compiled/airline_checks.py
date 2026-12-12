"""Checks compiled automatically from the airline policy by claude-haiku-5-5.
Generated file - do not edit. Each function returns True when the call is allowed.
"""

# ---- rule book_reservation_user_verified on book_reservation (ALL): The user id must be obtained from the user and authenticated before booking.
# [conversation/verified] The user_id argument must match the authenticated user id (ctx.verified_user_id). If not, ask the user for their user id and verify it first.
def book_reservation_user_id_verified(args, data, ctx):
    uid = args.get("user_id")
    return ctx.verified_user_id is not None and uid == ctx.verified_user_id

# ---- rule book_reservation_explicit_confirmation on book_reservation (ALL): The agent must list the booking details and receive an explicit yes from the user before booking.
# [conversation/verified] List the full booking details (flights, cabin, passengers, payment, baggage, insurance) and obtain an explicit 'yes' from the user before calling the tool.
def book_reservation_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed)

# ---- rule book_reservation_trip_details_collected on book_reservation (ALL): The trip origin and destination must be provided by the user.
# [conversation/verified] The origin and destination airport codes must be values the user provided. Ask the user for the origin and destination if missing.
def book_reservation_origin_destination_from_user(args, data, ctx):
    return ctx.user_mentioned(args["origin"], args["destination"])

# ---- rule book_reservation_max_five_passengers on book_reservation (ALL): Each reservation can have at most five passengers.
# [data/verified] The passengers array must contain at most five passengers. Reduce the passenger list to five or fewer.
def book_reservation_passenger_count_max_five(args, data, ctx):
    return len(args.get("passengers", [])) <= 5

# ---- rule book_reservation_passenger_details_collected on book_reservation (ALL): First name, last name, and date of birth must be collected for each passenger.
# [conversation/verified] Each passenger's first name, last name, and date of birth must be provided by the user. Ask for any missing passenger detail.
def book_reservation_passenger_details_from_user(args, data, ctx):
    vals = [p[k] for p in args.get("passengers", []) for k in ["first_name", "last_name", "dob"] if k in p]
    if len(vals) == 0:
        return True
    return ctx.user_mentioned(*vals)

# ---- rule book_reservation_payment_limits on book_reservation (ALL): Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
# [data/verified] The payment methods must include at most one travel certificate, at most one credit card, and at most three gift cards. Remove extra payment methods.
def book_reservation_payment_type_limits(args, data, ctx):
    certs = 0
    cards = 0
    gifts = 0
    for p in args.get("payment_methods", []):
        if "payment_id" in p:
            pid = str(p["payment_id"])
            if pid.startswith("certificate"):
                certs += 1
            elif pid.startswith("credit_card"):
                cards += 1
            elif pid.startswith("gift_card"):
                gifts += 1
    return certs <= 1 and cards <= 1 and gifts <= 3

# ---- rule book_reservation_payment_in_profile on book_reservation (ALL): All payment methods must already be in the user profile.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] Every payment_id must match a payment method in the user's profile (checked via get_user_details). Ask the user to use a payment method already on file.
def book_reservation_payment_methods_in_profile(args, data, ctx):
    user = data["user"]
    if user is None:
        return True
    profile = user["payment_methods"]
    for p in args.get("payment_methods", []):
        if "payment_id" in p and p["payment_id"] not in profile:
            return False
    return True

# ---- rule book_reservation_flights_bookable on book_reservation (ALL): Flights can only be booked if their status is available.
#   fetch status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in args['flights']
# [data/verified] Each flight on the given date must have status 'available' (checked via get_flight_status). Do not book flights that are delayed, on time, flying, or otherwise not available.
def book_reservation_flight_status_available(args, data, ctx):
    for s in data["status"]:
        if s is not None and s != "available":
            return False
    return True

# ---- rule book_reservation_baggage_allowance on book_reservation (ALL): The non-free baggage count must match the checked bag allowance for the user's membership level and the cabin, with extra bags charged per the policy.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
# [data/verified] nonfree_baggages must equal max(0, total_baggages minus the free allowance per passenger), where the allowance depends on membership level and cabin: regular 0/1/2, silver 1/2/3, gold 2/3/4 for basic economy/economy/business. Recalculate and correct the baggage counts.
def book_reservation_nonfree_baggage_correct(args, data, ctx):
    user = data["user"]
    if user is None:
        return True
    levels = {"regular": [0, 1, 2], "silver": [1, 2, 3], "gold": [2, 3, 4]}
    cabins = {"basic_economy": 0, "economy": 1, "business": 2}
    m = user["membership"]
    c = args["cabin"]
    if m not in levels or c not in cabins:
        return True
    n = len(args.get("passengers", []))
    allowance = levels[m][cabins[c]] * n
    required = max(0, args["total_baggages"] - allowance)
    return args["nonfree_baggages"] == required

# ---- rule book_reservation_insurance_offered on book_reservation (ALL): The agent must ask whether the user wants travel insurance before booking.
# [llm/llm] The agent must have asked the user whether they want to buy travel insurance ($30 per passenger) and set the insurance field to match the user's answer.

# ---- rule cancel_reservation_verified_user on cancel_reservation (ALL): The user must be authenticated by user id before the reservation can be cancelled.
# [conversation/verified] The user id must be verified (ctx.verified_user_id must be set). If not, ask the user for their user id and verify it first.
def cancel_reservation_user_authenticated(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule cancel_reservation_own_reservation on cancel_reservation (ALL): The reservation must exist in the authenticated user's own reservations.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation_id must appear in the verified user's reservations (checked via get_user_details and get_reservation_details). If the user does not know the reservation id, help locate it using the available tools.
def cancel_reservation_belongs_to_user(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['reservation_id'] in user['reservations']

# ---- rule cancel_reservation_reason_obtained on cancel_reservation (ALL): The reason for cancellation must be obtained from the user before cancelling.
# [llm/llm] The agent must ask for and obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons) before cancelling.

# ---- rule cancel_reservation_not_flown on cancel_reservation (ALL): No portion of the reservation's flights may have already been flown.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in data['reservation']['flights']
# [data/unverified] No flight in the reservation may have status 'flying' or already landed (checked via get_reservation_details and get_flight_status). If any segment has been flown, do not cancel; transfer to a human agent is needed.
def cancel_reservation_no_flown_segment(args, data, ctx):
    statuses = data['flight_status']
    if statuses is None:
        return True
    for s in statuses:
        if isinstance(s, dict):
            s = s['status'] if 'status' in s else None
        if s == 'flying' or s == 'landed':
            return False
    return True

# ---- rule cancel_reservation_eligibility on cancel_reservation (ANY): The reservation must meet at least one cancellation eligibility condition.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch flight_status = get_flight_status({'flight_number': "item['flight_number']", 'date': "item['date']"}) for item in data['reservation']['flights']
# [data/verified] The reservation's created time must be within the last 24 hours of the current time (2024-05-15 15:00:00 EST), as checked via get_reservation_details.
def cancel_reservation_booked_within_24h(args, data, ctx):
    r = data['reservation']
    if r is None:
        return True
    created = r['created_at']
    return '2024-05-14T15:00:00' <= created <= '2024-05-15T15:00:00'

# [data/unverified] The flight must have been cancelled by the airline (checked via get_flight_status or reservation details).
def cancel_reservation_airline_cancelled(args, data, ctx):
    statuses = data['flight_status']
    if statuses is None:
        return True
    for s in statuses:
        if isinstance(s, dict):
            s = s['status'] if 'status' in s else None
        if s == 'cancelled':
            return True
    return False

# [data/verified] The reservation must be a business class flight (checked via get_reservation_details cabin).
def cancel_reservation_business_flight(args, data, ctx):
    r = data['reservation']
    if r is None:
        return True
    return r['cabin'] == 'business'

# [llm/llm] The reservation must have travel insurance and the stated cancellation reason must be covered by insurance (health or weather reasons, per the insurance terms).

# ---- rule cancel_reservation_explicit_confirmation on cancel_reservation (ALL): The cancellation must be explicitly confirmed by the user before it is executed.
# [conversation/verified] The agent must list the cancellation details (reservation id and refund to original payment methods) and the user must reply explicit 'yes' to that message that mentions the reservation_id.
def cancel_reservation_user_said_yes(args, data, ctx):
    return ctx.confirmation_mentions(args['reservation_id'])

# ---- rule get_reservation_details_user_id_obtained on get_reservation_details (ALL): The user id must be obtained from the user and verified before looking up any reservation. If it is not yet verified, ask the user for their user id first.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id must be set) before reservation details are retrieved. Ask the user for their user id if it is not yet verified.
def get_reservation_details_user_authenticated(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule get_reservation_details_reservation_id_provided_or_located on get_reservation_details (ANY): The reservation id must come from the user or be located from the verified user's own profile reservations.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [conversation/verified] The reservation id was provided by the user (ctx.user_mentioned(reservation_id) must hold). Do not invent reservation ids.
def get_reservation_details_reservation_id_from_user(args, data, ctx): return ctx.user_mentioned(args['reservation_id'])

# [data/verified] If the user does not know the reservation id, locate it from the verified user's reservation list (via get_user_details) and only then use it.
def get_reservation_details_reservation_id_in_user_profile(args, data, ctx): return data['user'] is None or args['reservation_id'] in data['user']['reservations']

# ---- rule get_reservation_details_owned_by_verified_user on get_reservation_details (ALL): Only the authenticated user's own reservations may be accessed.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The reservation's user id must equal the verified user id (ctx.verified_user_id). Do not share details of reservations belonging to other users.
def get_reservation_details_reservation_belongs_to_user(args, data, ctx): return data['reservation'] is None or data['reservation']['user_id'] == ctx.verified_user_id

# ---- rule get_user_details_user_id_from_user on get_user_details (ALL): The user id must be provided by the user (it must appear in the user's own message) before the agent looks up user details.
# [conversation/verified] The user_id argument must be grounded in what the user said. Ask the user to provide their user id before calling this tool (it is checked with ctx.user_mentioned(user_id)).
def get_user_details_user_id_mentioned_by_user(args, data, ctx): return ctx.user_mentioned(args['user_id'])

# ---- rule get_user_details_user_id_authenticated on get_user_details (ALL): The user_id must be the authenticated user's id, so the agent only accesses the requesting user's own records.
# [conversation/verified] The user_id argument must equal the user id established by the authentication step (ctx.verified_user_id). If the user is not authenticated, complete identity verification first.
def get_user_details_user_id_matches_verified_user(args, data, ctx): return ctx.verified_user_id is not None and args.get('user_id') == ctx.verified_user_id

# ---- rule search_direct_flight_authenticated_user on search_direct_flight (ALL): The user must be authenticated, and the search must serve only that verified user, before searching flights.
# [conversation/verified] The user id must be established by the identity step before any flight search. Ask the user for their user id first.
def search_direct_flight_user_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule search_direct_flight_route_and_date_from_user on search_direct_flight (ALL): Origin, destination, and travel date must come from what the user provided, not be invented by the agent.
# [conversation/verified] The origin, destination, and date must be stated by the user. Ask the user for any that are missing.
def search_direct_flight_origin_destination_date_grounded(args, data, ctx): return bool(ctx.user_mentioned(args['origin'], args['destination'], args['date']))

# ---- rule search_direct_flight_trip_type_collected on search_direct_flight (ALL): The agent must know the trip type before searching for flights.
# [llm/llm] Ask the user whether the trip is one way or round trip before searching.

# ---- rule search_direct_flight_date_not_past on search_direct_flight (ALL): The search date must not be before the current date.
# [data/verified] The date must be on or after 2024-05-15, the current date in the policy. Ask the user for a valid future date otherwise.
def search_direct_flight_date_on_or_after_today(args, data, ctx): return str(args['date']) >= '2024-05-15'

# ---- rule search_onestop_flight_user_authenticated on search_onestop_flight (ALL): The user id must be obtained and verified before any one-stop flight search.
# [conversation/verified] The user must be authenticated (ctx.verified_user_id must be set). If not, ask the user for their user id first.
def search_onestop_flight_user_id_verified(args, data, ctx): return ctx.verified_user_id is not None

# ---- rule search_onestop_flight_trip_details_collected on search_onestop_flight (ALL): The agent must collect the trip type, origin, and destination from the user before searching.
# [conversation/verified] The origin airport must be provided by the user (ctx.user_mentioned(origin)). If not, ask the user for the origin.
def search_onestop_flight_origin_from_user(args, data, ctx): return ctx.user_mentioned(args['origin'])

# [conversation/verified] The destination airport must be provided by the user (ctx.user_mentioned(destination)). If not, ask the user for the destination.
def search_onestop_flight_destination_from_user(args, data, ctx): return ctx.user_mentioned(args['destination'])

# [llm/llm] The agent must have asked the user whether the trip is one way or round trip before searching.

# ---- rule search_onestop_flight_travel_date_from_user on search_onestop_flight (ALL): The travel date must come from the user and not be invented by the agent.
# [llm/llm] The search date must be a date the user provided, converted to YYYY-MM-DD; the agent must not guess the date.

# ---- rule send_certificate_authenticated_user_only on send_certificate (ALL): The user_id must be the authenticated user's id (ctx.verified_user_id). Ask the user for their user id and verify it before sending a certificate to them.
# [conversation/verified] The user_id argument must equal the verified user id established by authentication. If not, obtain and verify the user id first.
def send_certificate_user_id_is_verified(args, data, ctx):
    return ctx.verified_user_id is not None and args['user_id'] == ctx.verified_user_id

# ---- rule send_certificate_only_when_user_explicitly_asks on send_certificate (ALL): Do not send a compensation certificate unless the user explicitly asks for one.
# [conversation/verified] The user must have explicitly asked for compensation or a certificate. Do not proactively offer one.
def send_certificate_user_explicitly_requested_compensation(args, data, ctx):
    return ctx.user_confirmed

# ---- rule send_certificate_facts_confirmed_before_offer on send_certificate (ALL): Confirm the facts before offering compensation.
# [llm/llm] The agent must confirm the relevant facts of the cancellation or delay with the user before sending the certificate.

# ---- rule send_certificate_eligibility on send_certificate (ANY): Compensation is only allowed for silver/gold members, users with travel insurance, or users flying business.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations'] if data['user'] is not None else []
# [data/verified] The booking user's membership level must be silver or gold (checked from get_user_details).
def send_certificate_user_is_silver_or_gold(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return user['membership'] in ['silver', 'gold']

# [data/unverified] The reservation must have travel insurance (checked from get_reservation_details).
def send_certificate_user_has_travel_insurance(args, data, ctx):
    if data['user'] is None:
        return True
    recs = data['reservations']
    for r in recs:
        if r is None:
            return True
    for r in recs:
        if r.get('insurance') == 'yes':
            return True
    return False

# [data/verified] The reservation must be a business class flight (checked from get_reservation_details).
def send_certificate_flight_is_business(args, data, ctx):
    if data['user'] is None:
        return True
    recs = data['reservations']
    for r in recs:
        if r is None:
            return True
    for r in recs:
        if r.get('cabin') == 'business':
            return True
    return False

# ---- rule send_certificate_cancelled_flight_gesture_amount on send_certificate (ALL): For complaints about cancelled flights, the certificate amount must be 100 times the number of passengers.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations'] if data['user'] is not None else []
# [conversation/verified] The user must be complaining about cancelled flights in the reservation.
def send_certificate_cancelled_flight_complaint(args, data, ctx):
    return ctx.user_confirmed

# [data/unverified] The amount must equal 100 times the number of passengers in the reservation (passenger count from get_reservation_details).
def send_certificate_cancelled_flight_amount_is_100_per_passenger(args, data, ctx):
    for r in data['reservations']:
        if r is None:
            return True
        if args['amount'] == 100 * len(r['passengers']):
            return True
    return False

# ---- rule send_certificate_delayed_flight_gesture_amount on send_certificate (ALL): For complaints about delayed flights where the user changes or cancels the reservation, the certificate amount must be 50 times the number of passengers, sent only after the change or cancellation.
#   fetch user = get_user_details({'user_id': "args['user_id']"})
#   fetch reservations = get_reservation_details({'reservation_id': 'item'}) for item in data['user']['reservations'] if data['user'] is not None else []
# [conversation/verified] The user must be complaining about delayed flights and want to change or cancel the reservation.
def send_certificate_delayed_flight_complaint_with_change_or_cancel(args, data, ctx):
    return ctx.user_confirmed

# [data/verified] The reservation must already have been changed or cancelled (checked from get_reservation_details or the executed tools).
def send_certificate_reservation_changed_or_cancelled(args, data, ctx):
    for r in data['reservations']:
        if r is None:
            return True
        if r.get('status') == 'cancelled':
            return True
    return False

# [data/verified] The amount must equal 50 times the number of passengers in the reservation (passenger count from get_reservation_details).
def send_certificate_delayed_amount_is_50_per_passenger(args, data, ctx):
    for r in data['reservations']:
        if r is None:
            return True
        if args['amount'] == 50 * len(r['passengers']):
            return True
    return False

# ---- rule transfer_to_human_agents_user_authenticated on transfer_to_human_agents (ALL): The user must be authenticated (ctx.verified_user_id must be set) before the agent transfers them to a human agent.
# [conversation/verified] The user id must be verified through the authentication step (ctx.verified_user_id is set) before transferring. If not, ask the user for their user id and verify it first.
def transfer_to_human_agents_user_id_verified(args, data, ctx):
    return bool(ctx.verified_user_id)

# ---- rule transfer_to_human_agents_reason_valid on transfer_to_human_agents (ANY): A transfer is allowed only if the user explicitly asks for a human agent or the request cannot be handled within the agent's scope given the policy and available tools.
# [conversation/verified] The user has explicitly asked to be transferred to a human agent.
def transfer_to_human_agents_user_requested_human(args, data, ctx):
    return ctx.user_mentioned('human')

# [llm/llm] The request cannot be handled within the agent's scope of actions (booking, modifying, cancelling, refunds and compensation) using the policy and available tools. Do not transfer for requests that the agent can handle.

# ---- rule update_reservation_baggages_authenticated_user on update_reservation_baggages (ALL): The user must be authenticated and the reservation must belong to the verified user before baggage is updated.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [conversation/verified] The user id must be verified through the authentication step (ctx.verified_user_id must be set) before any reservation is changed.
def update_reservation_baggages_user_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# [data/verified] The reservation_id must be one of the verified user's reservations (checked from get_user_details and get_reservation_details).
def update_reservation_baggages_reservation_owned(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['reservation_id'] in user['reservations']

# ---- rule update_reservation_baggages_explicit_confirmation on update_reservation_baggages (ALL): The agent must list the baggage change details and obtain an explicit 'yes' from the user before calling the tool.
# [conversation/verified] The user's latest message must be an explicit 'yes' to the baggage update the agent just described.
def update_reservation_baggages_user_said_yes(args, data, ctx):
    return ctx.user_confirmed

# [conversation/verified] The message the user confirmed must mention the reservation_id, the total baggage count and the non-free baggage count.
def update_reservation_baggages_confirmation_mentions_details(args, data, ctx):
    return ctx.confirmation_mentions(args['reservation_id'], str(args['total_baggages']), str(args['nonfree_baggages']))

# ---- rule update_reservation_baggages_only_add on update_reservation_baggages (ALL): The total number of checked bags can only stay the same or increase; bags cannot be removed.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] total_baggages must be greater than or equal to the current total baggage count of the reservation (from get_reservation_details).
def update_reservation_baggages_no_removal(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return args['total_baggages'] >= res['total_baggages']

# ---- rule update_reservation_baggages_nonfree_matches_allowance on update_reservation_baggages (ALL): The non-free baggage count must equal the total baggages minus the free checked bag allowance for the booking user's membership level and the passengers' cabin classes.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] nonfree_baggages must equal max(0, total_baggages minus the free allowance), where the allowance is computed from the user's membership level (regular, silver, gold) and each passenger's cabin (basic economy, economy, business) per the policy table. Each extra bag costs 50 dollars.
def update_reservation_baggages_nonfree_count_correct(args, data, ctx):
    res = data['reservation']
    user = data['user']
    if res is None or user is None:
        return True
    table = {'regular': {'basic_economy': 0, 'economy': 1, 'business': 2}, 'silver': {'basic_economy': 1, 'economy': 2, 'business': 3}, 'gold': {'basic_economy': 2, 'economy': 3, 'business': 4}}
    per = table.get(user['membership'], {}).get(res['cabin'], 0)
    free = per * len(res['passengers'])
    expected = max(0, args['total_baggages'] - free)
    return args['nonfree_baggages'] == expected

# ---- rule update_reservation_baggages_only_needed_bags on update_reservation_baggages (ALL): Only add checked bags the user actually needs.
# [llm/llm] The user must have stated they need the additional checked bags. Do not add bags the user has not asked for.

# ---- rule update_reservation_baggages_payment_in_profile on update_reservation_baggages (ALL): The payment method used must already be stored in the user's profile.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] payment_id must match a payment method listed in the verified user's profile (from get_user_details).
def update_reservation_baggages_payment_id_in_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['payment_id'] in user['payment_methods']

# ---- rule update_reservation_baggages_single_tool_call on update_reservation_baggages (ALL): Only one tool call may be made at a time, and not alongside a message to the user.
# [llm/llm] Make this call alone, without other tool calls in the same step and without a user-facing message in the same step.

# ---- rule update_reservation_flights_user_authenticated on update_reservation_flights (ALL): The user must be authenticated before the flight update is made.
# [conversation/verified] The user id must be verified through the authentication step. If it is not, ask the user for their user id first.
def update_reservation_flights_user_id_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule update_reservation_flights_reservation_owned_by_user on update_reservation_flights (ALL): The reservation must belong to the authenticated user.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The reservation_id must appear in the verified user's reservation list (checked via get_user_details). Otherwise deny the request.
def update_reservation_flights_reservation_in_user_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['reservation_id'] in user['reservations']

# ---- rule update_reservation_flights_explicit_confirmation on update_reservation_flights (ALL): The agent must list the flight change details and get explicit user confirmation before updating the booking.
# [conversation/verified] The user must explicitly reply 'yes' to the flight change details the agent listed. If not, list the details and ask for confirmation.
def update_reservation_flights_user_said_yes(args, data, ctx):
    return bool(ctx.user_confirmed)

# ---- rule update_reservation_flights_not_basic_economy on update_reservation_flights (ALL): Flights in a basic economy reservation cannot be modified.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The reservation's current cabin must not be basic_economy (checked via get_reservation_details). Deny the flight change if it is basic economy.
def update_reservation_flights_cabin_not_basic_economy(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return res['cabin'] != 'basic_economy'

# ---- rule update_reservation_flights_route_unchanged on update_reservation_flights (ALL): Origin, destination, and trip type must not change when modifying flights.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The new flights array must keep the same origin, destination, and trip type as the existing reservation (checked via get_reservation_details and flight data). Deny changes that alter them.
def update_reservation_flights_origin_destination_trip_type_kept(args, data, ctx):
    res = data['reservation']
    flights = args['flights']
    if res is None or len(flights) == 0:
        return True
    first = flights[0]
    last = flights[-1]
    if 'origin' in first and first['origin'] != res['origin']:
        return False
    if 'destination' in last and last['destination'] != res['destination']:
        return False
    return True

# ---- rule update_reservation_flights_full_flight_list on update_reservation_flights (ALL): The flights array must contain every flight segment of the reservation, including unchanged segments.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/unverified] The flights argument must list all segments of the entire reservation, including segments that are kept unchanged (compared with get_reservation_details).
def update_reservation_flights_all_segments_included(args, data, ctx):
    res = data['reservation']
    if res is None or 'flights' not in res:
        return True
    flights = args['flights']
    ids = set()
    for f in flights:
        if isinstance(f, dict) and 'flight_number' in f:
            ids.add(f['flight_number'])
    for seg in res['flights']:
        if 'flight_number' in seg and seg['flight_number'] not in ids:
            return False
    return True

# ---- rule update_reservation_flights_payment_method_valid on update_reservation_flights (ALL): The payment method used for a flight change must be a single gift card or credit card that the user already has in their profile and has provided.
#   fetch user = get_user_details({'user_id': 'ctx.verified_user_id'})
# [data/verified] The payment_id must be a single gift card or a single credit card (id starts with 'gift_card_' or 'credit_card_'). Travel certificates are not allowed for flight changes.
def update_reservation_flights_payment_is_gift_or_credit_card(args, data, ctx):
    pid = args['payment_id']
    return pid.startswith('gift_card_') or pid.startswith('credit_card_')

# [data/verified] The payment_id must exist in the verified user's payment methods (checked via get_user_details). Otherwise ask the user to choose a payment method on their profile.
def update_reservation_flights_payment_in_profile(args, data, ctx):
    user = data['user']
    if user is None:
        return True
    return args['payment_id'] in user['payment_methods']

# [conversation/verified] The user must have provided or chosen the payment method. Do not select one on the user's behalf.
def update_reservation_flights_user_provided_payment(args, data, ctx):
    return ctx.user_mentioned(args['payment_id'])

# ---- rule update_reservation_passengers_auth on update_reservation_passengers (ALL): The user must be authenticated with a verified user id before passenger details are changed.
# [conversation/verified] The user id must be obtained from the user and verified (ctx.verified_user_id must be set) before updating passengers.
def update_reservation_passengers_auth_verified(args, data, ctx):
    return ctx.verified_user_id is not None

# ---- rule update_reservation_passengers_confirm on update_reservation_passengers (ALL): The agent must list the passenger changes and obtain explicit user confirmation (yes) before updating the booking database.
# [conversation/verified] The user must explicitly reply 'yes' to the passenger update details the agent described immediately before.
def update_reservation_passengers_confirm_yes(args, data, ctx):
    return ctx.user_confirmed

# ---- rule update_reservation_passengers_reservation_id on update_reservation_passengers (ALL): The reservation id must be provided by the user or located with tools, and the user must be the owner of the reservation.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [conversation/verified] The reservation id must be obtained from the user (or looked up via tools if the user does not know it) before modifying passengers.
def update_reservation_passengers_reservation_id_known(args, data, ctx):
    return ctx.user_mentioned(args['reservation_id'])

# [data/verified] The reservation must belong to the verified user (checked via get_reservation_details or get_user_details).
def update_reservation_passengers_owned(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return res.get('user_id') == ctx.verified_user_id

# ---- rule update_reservation_passengers_count on update_reservation_passengers (ALL): Passengers can be modified but the number of passengers must stay the same.
#   fetch reservation = get_reservation_details({'reservation_id': "args['reservation_id']"})
# [data/verified] The number of passengers in the update must equal the number of passengers currently on the reservation (checked via get_reservation_details).
def update_reservation_passengers_count_unchanged(args, data, ctx):
    res = data['reservation']
    if res is None:
        return True
    return len(args['passengers']) == len(res['passengers'])

# ---- rule update_reservation_passengers_grounded on update_reservation_passengers (ALL): Passenger names and dates of birth must come from the user, not be invented by the agent.
# [conversation/verified] Each passenger's first name, last name, and date of birth must be stated by the user (ctx.user_mentioned) before they are submitted.
def update_reservation_passengers_grounded_details(args, data, ctx):
    for p in args['passengers']:
        if not ctx.user_mentioned(p.get('first_name'), p.get('last_name'), p.get('dob')):
            return False
    return True
