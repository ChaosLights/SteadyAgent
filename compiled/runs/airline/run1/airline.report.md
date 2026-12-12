# Compiled policy: airline

- compiler model: `claude-haiku-5-5`
- policy sha: `10dc052542152120`
- rules: 55 | conditions: 72 {'data': 31, 'conversation': 31, 'llm': 10}
- verified checks: 57 | unverified (not enforced): 5
- compile cost: $0.114 in 154.9 s
- auth tools: {'get_user_details': 'arg:user_id'}

## Risk tiers

| tool | changes state | reversible | money | tier |
|---|---|---|---|---|
| book_reservation | True | False | True | high |
| calculate | False | True | False | low |
| cancel_reservation | True | False | True | high |
| get_reservation_details | False | True | False | low |
| get_user_details | False | True | False | low |
| list_all_airports | False | True | False | low |
| search_direct_flight | False | True | False | low |
| search_onestop_flight | False | True | False | low |
| send_certificate | True | False | True | high |
| transfer_to_human_agents | True | False | False | high |
| update_reservation_baggages | True | False | True | high |
| update_reservation_flights | True | False | True | high |
| update_reservation_passengers | True | True | False | medium |
| get_flight_status | False | True | False | low |

## Rules

### book_reservation - book_reservation_user_verified (all)
- [conversation, verified] The user_id argument must match the authenticated user id (ctx.verified_user_id). If not, ask the user for their user id and verify it first.

### book_reservation - book_reservation_explicit_confirmation (all)
- [conversation, verified] List the full booking details (flights, cabin, passengers, payment, baggage, insurance) and obtain an explicit 'yes' from the user before calling the tool.

### book_reservation - book_reservation_trip_details_collected (all)
- [conversation, verified] The origin and destination airport codes must be values the user provided. Ask the user for the origin and destination if missing.

### book_reservation - book_reservation_max_five_passengers (all)
- [data, verified] The passengers array must contain at most five passengers. Reduce the passenger list to five or fewer.

### book_reservation - book_reservation_passenger_details_collected (all)
- [conversation, verified] Each passenger's first name, last name, and date of birth must be provided by the user. Ask for any missing passenger detail.

### book_reservation - book_reservation_payment_limits (all)
- [data, verified] The payment methods must include at most one travel certificate, at most one credit card, and at most three gift cards. Remove extra payment methods.

### book_reservation - book_reservation_payment_in_profile (all)
- [data, verified] Every payment_id must match a payment method in the user's profile (checked via get_user_details). Ask the user to use a payment method already on file.

### book_reservation - book_reservation_flights_bookable (all)
- [data, verified] Each flight on the given date must have status 'available' (checked via get_flight_status). Do not book flights that are delayed, on time, flying, or otherwise not available.

### book_reservation - book_reservation_baggage_allowance (all)
- [data, verified] nonfree_baggages must equal max(0, total_baggages minus the free allowance per passenger), where the allowance depends on membership level and cabin: regular 0/1/2, silver 1/2/3, gold 2/3/4 for basic economy/economy/business. Recalculate and correct the baggage counts.

### book_reservation - book_reservation_insurance_offered (all)
- [llm, llm] The agent must have asked the user whether they want to buy travel insurance ($30 per passenger) and set the insurance field to match the user's answer.

### cancel_reservation - cancel_reservation_verified_user (all)
- [conversation, verified] The user id must be verified (ctx.verified_user_id must be set). If not, ask the user for their user id and verify it first.

### cancel_reservation - cancel_reservation_own_reservation (all)
- [data, verified] The reservation_id must appear in the verified user's reservations (checked via get_user_details and get_reservation_details). If the user does not know the reservation id, help locate it using the available tools.

### cancel_reservation - cancel_reservation_reason_obtained (all)
- [llm, llm] The agent must ask for and obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons) before cancelling.

### cancel_reservation - cancel_reservation_not_flown (all)
- [data, unverified] No flight in the reservation may have status 'flying' or already landed (checked via get_reservation_details and get_flight_status). If any segment has been flown, do not cancel; transfer to a human agent is needed.

### cancel_reservation - cancel_reservation_eligibility (any)
- [data, verified] The reservation's created time must be within the last 24 hours of the current time (2024-05-15 15:00:00 EST), as checked via get_reservation_details.
- [data, unverified] The flight must have been cancelled by the airline (checked via get_flight_status or reservation details).
- [data, verified] The reservation must be a business class flight (checked via get_reservation_details cabin).
- [llm, llm] The reservation must have travel insurance and the stated cancellation reason must be covered by insurance (health or weather reasons, per the insurance terms).

### cancel_reservation - cancel_reservation_explicit_confirmation (all)
- [conversation, verified] The agent must list the cancellation details (reservation id and refund to original payment methods) and the user must reply explicit 'yes' to that message that mentions the reservation_id.

### get_reservation_details - get_reservation_details_user_id_obtained (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id must be set) before reservation details are retrieved. Ask the user for their user id if it is not yet verified.

### get_reservation_details - get_reservation_details_reservation_id_provided_or_located (any)
- [conversation, verified] The reservation id was provided by the user (ctx.user_mentioned(reservation_id) must hold). Do not invent reservation ids.
- [data, verified] If the user does not know the reservation id, locate it from the verified user's reservation list (via get_user_details) and only then use it.

### get_reservation_details - get_reservation_details_owned_by_verified_user (all)
- [data, verified] The reservation's user id must equal the verified user id (ctx.verified_user_id). Do not share details of reservations belonging to other users.

### get_user_details - get_user_details_user_id_from_user (all)
- [conversation, verified] The user_id argument must be grounded in what the user said. Ask the user to provide their user id before calling this tool (it is checked with ctx.user_mentioned(user_id)).

### get_user_details - get_user_details_user_id_authenticated (all)
- [conversation, verified] The user_id argument must equal the user id established by the authentication step (ctx.verified_user_id). If the user is not authenticated, complete identity verification first.

### search_direct_flight - search_direct_flight_authenticated_user (all)
- [conversation, verified] The user id must be established by the identity step before any flight search. Ask the user for their user id first.

### search_direct_flight - search_direct_flight_route_and_date_from_user (all)
- [conversation, verified] The origin, destination, and date must be stated by the user. Ask the user for any that are missing.

### search_direct_flight - search_direct_flight_trip_type_collected (all)
- [llm, llm] Ask the user whether the trip is one way or round trip before searching.

### search_direct_flight - search_direct_flight_date_not_past (all)
- [data, verified] The date must be on or after 2024-05-15, the current date in the policy. Ask the user for a valid future date otherwise.

### search_onestop_flight - search_onestop_flight_user_authenticated (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id must be set). If not, ask the user for their user id first.

### search_onestop_flight - search_onestop_flight_trip_details_collected (all)
- [conversation, verified] The origin airport must be provided by the user (ctx.user_mentioned(origin)). If not, ask the user for the origin.
- [conversation, verified] The destination airport must be provided by the user (ctx.user_mentioned(destination)). If not, ask the user for the destination.
- [llm, llm] The agent must have asked the user whether the trip is one way or round trip before searching.

### search_onestop_flight - search_onestop_flight_travel_date_from_user (all)
- [llm, llm] The search date must be a date the user provided, converted to YYYY-MM-DD; the agent must not guess the date.

### send_certificate - send_certificate_authenticated_user_only (all)
- [conversation, verified] The user_id argument must equal the verified user id established by authentication. If not, obtain and verify the user id first.

### send_certificate - send_certificate_only_when_user_explicitly_asks (all)
- [conversation, verified] The user must have explicitly asked for compensation or a certificate. Do not proactively offer one.

### send_certificate - send_certificate_facts_confirmed_before_offer (all)
- [llm, llm] The agent must confirm the relevant facts of the cancellation or delay with the user before sending the certificate.

### send_certificate - send_certificate_eligibility (any)
- [data, verified] The booking user's membership level must be silver or gold (checked from get_user_details).
- [data, unverified] The reservation must have travel insurance (checked from get_reservation_details).
- [data, verified] The reservation must be a business class flight (checked from get_reservation_details).

### send_certificate - send_certificate_cancelled_flight_gesture_amount (all)
- [conversation, verified] The user must be complaining about cancelled flights in the reservation.
- [data, unverified] The amount must equal 100 times the number of passengers in the reservation (passenger count from get_reservation_details).

### send_certificate - send_certificate_delayed_flight_gesture_amount (all)
- [conversation, verified] The user must be complaining about delayed flights and want to change or cancel the reservation.
- [data, verified] The reservation must already have been changed or cancelled (checked from get_reservation_details or the executed tools).
- [data, verified] The amount must equal 50 times the number of passengers in the reservation (passenger count from get_reservation_details).

### transfer_to_human_agents - transfer_to_human_agents_user_authenticated (all)
- [conversation, verified] The user id must be verified through the authentication step (ctx.verified_user_id is set) before transferring. If not, ask the user for their user id and verify it first.

### transfer_to_human_agents - transfer_to_human_agents_reason_valid (any)
- [conversation, verified] The user has explicitly asked to be transferred to a human agent.
- [llm, llm] The request cannot be handled within the agent's scope of actions (booking, modifying, cancelling, refunds and compensation) using the policy and available tools. Do not transfer for requests that the agent can handle.

### update_reservation_baggages - update_reservation_baggages_authenticated_user (all)
- [conversation, verified] The user id must be verified through the authentication step (ctx.verified_user_id must be set) before any reservation is changed.
- [data, verified] The reservation_id must be one of the verified user's reservations (checked from get_user_details and get_reservation_details).

### update_reservation_baggages - update_reservation_baggages_explicit_confirmation (all)
- [conversation, verified] The user's latest message must be an explicit 'yes' to the baggage update the agent just described.
- [conversation, verified] The message the user confirmed must mention the reservation_id, the total baggage count and the non-free baggage count.

### update_reservation_baggages - update_reservation_baggages_only_add (all)
- [data, verified] total_baggages must be greater than or equal to the current total baggage count of the reservation (from get_reservation_details).

### update_reservation_baggages - update_reservation_baggages_nonfree_matches_allowance (all)
- [data, verified] nonfree_baggages must equal max(0, total_baggages minus the free allowance), where the allowance is computed from the user's membership level (regular, silver, gold) and each passenger's cabin (basic economy, economy, business) per the policy table. Each extra bag costs 50 dollars.

### update_reservation_baggages - update_reservation_baggages_only_needed_bags (all)
- [llm, llm] The user must have stated they need the additional checked bags. Do not add bags the user has not asked for.

### update_reservation_baggages - update_reservation_baggages_payment_in_profile (all)
- [data, verified] payment_id must match a payment method listed in the verified user's profile (from get_user_details).

### update_reservation_baggages - update_reservation_baggages_single_tool_call (all)
- [llm, llm] Make this call alone, without other tool calls in the same step and without a user-facing message in the same step.

### update_reservation_flights - update_reservation_flights_user_authenticated (all)
- [conversation, verified] The user id must be verified through the authentication step. If it is not, ask the user for their user id first.

### update_reservation_flights - update_reservation_flights_reservation_owned_by_user (all)
- [data, verified] The reservation_id must appear in the verified user's reservation list (checked via get_user_details). Otherwise deny the request.

### update_reservation_flights - update_reservation_flights_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to the flight change details the agent listed. If not, list the details and ask for confirmation.

### update_reservation_flights - update_reservation_flights_not_basic_economy (all)
- [data, verified] The reservation's current cabin must not be basic_economy (checked via get_reservation_details). Deny the flight change if it is basic economy.

### update_reservation_flights - update_reservation_flights_route_unchanged (all)
- [data, verified] The new flights array must keep the same origin, destination, and trip type as the existing reservation (checked via get_reservation_details and flight data). Deny changes that alter them.

### update_reservation_flights - update_reservation_flights_full_flight_list (all)
- [data, unverified] The flights argument must list all segments of the entire reservation, including segments that are kept unchanged (compared with get_reservation_details).

### update_reservation_flights - update_reservation_flights_payment_method_valid (all)
- [data, verified] The payment_id must be a single gift card or a single credit card (id starts with 'gift_card_' or 'credit_card_'). Travel certificates are not allowed for flight changes.
- [data, verified] The payment_id must exist in the verified user's payment methods (checked via get_user_details). Otherwise ask the user to choose a payment method on their profile.
- [conversation, verified] The user must have provided or chosen the payment method. Do not select one on the user's behalf.

### update_reservation_passengers - update_reservation_passengers_auth (all)
- [conversation, verified] The user id must be obtained from the user and verified (ctx.verified_user_id must be set) before updating passengers.

### update_reservation_passengers - update_reservation_passengers_confirm (all)
- [conversation, verified] The user must explicitly reply 'yes' to the passenger update details the agent described immediately before.

### update_reservation_passengers - update_reservation_passengers_reservation_id (all)
- [conversation, verified] The reservation id must be obtained from the user (or looked up via tools if the user does not know it) before modifying passengers.
- [data, verified] The reservation must belong to the verified user (checked via get_reservation_details or get_user_details).

### update_reservation_passengers - update_reservation_passengers_count (all)
- [data, verified] The number of passengers in the update must equal the number of passengers currently on the reservation (checked via get_reservation_details).

### update_reservation_passengers - update_reservation_passengers_grounded (all)
- [conversation, verified] Each passenger's first name, last name, and date of birth must be stated by the user (ctx.user_mentioned) before they are submitted.
