# Compiled policy: airline

- compiler model: `claude-haiku-5-5`
- policy sha: `10dc052542152120`
- rules: 60 | conditions: 80 {'data': 33, 'conversation': 39, 'llm': 8}
- verified checks: 72 | unverified (not enforced): 0
- compile cost: $0.114 in 150.3 s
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

### book_reservation - book_reservation_user_authenticated (all)
- [conversation, verified] The user id must be established by the identity step. If it is not verified, ask the user for their user id first.

### book_reservation - book_reservation_explicit_confirmation (all)
- [conversation, verified] The user must explicitly say yes to the booking details listed by the agent (flights, dates, cabin, passengers, payment, baggage, insurance). If not, list the details and ask for confirmation.

### book_reservation - book_reservation_trip_details_collected (all)
- [conversation, verified] The trip type, origin, and destination must be stated by the user. Ask the user for any missing item.

### book_reservation - book_reservation_flights_available (all)
- [data, verified] Each flight on its date must have status 'available' (checked with get_flight_status). Delayed, on time, or flying flights cannot be booked.

### book_reservation - book_reservation_passenger_limit (all)
- [data, verified] The number of passengers must be at most five. Reduce the passenger list if it exceeds five.

### book_reservation - book_reservation_passenger_details_collected (all)
- [conversation, verified] Each passenger's first name, last name, and date of birth must be stated by the user. Ask for any missing details.

### book_reservation - book_reservation_same_flights_and_cabin (all)
- [llm, llm] Use one cabin class for every flight segment and every passenger, and make sure all passengers are on the same flights.

### book_reservation - book_reservation_payment_rules (all)
- [data, verified] Every payment method must already exist in the user's profile (checked with get_user_details).
- [data, verified] The reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.

### book_reservation - book_reservation_baggage_allowance (all)
- [data, verified] nonfree_baggages must equal the total checked bags minus the free allowance for the booking user's membership level and each passenger's cabin (regular: 0 basic economy, 1 economy, 2 business; silver: 1, 2, 3; gold: 2, 3, 4). Use get_user_details for membership.
- [llm, llm] Do not add checked bags the user does not need. Confirm the number of bags with the user.

### book_reservation - book_reservation_insurance_choice (all)
- [llm, llm] Ask the user whether they want travel insurance ($30 per passenger) and set insurance to 'yes' or 'no' to match their answer.

### calculate - calculate_rule_authenticated_user (all)
- [conversation, verified] ctx.verified_user_id must be set (the user id must be established) before calculating amounts tied to the user's account. If it is not set, ask the user for their user id first.

### cancel_reservation - cancel_reservation_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If it is not, first obtain the user id from the user and verify it.

### cancel_reservation - cancel_reservation_reservation_belongs_to_user (all)
- [data, verified] The reservation_id must appear in the reservations of the verified user (checked with get_user_details). Do not cancel a reservation that is not in this user's profile.

### cancel_reservation - cancel_reservation_reservation_id_known (all)
- [conversation, verified] The reservation_id must be one the user provided or one found via tools in this conversation. If the user does not know it, help locate it using available tools.

### cancel_reservation - cancel_reservation_reason_obtained (all)
- [llm, llm] The user must have stated a cancellation reason that is one of: change of plan, airline cancelled flight, or other reasons. Ask for the reason if it has not been given.

### cancel_reservation - cancel_reservation_no_flight_flown (all)
- [data, verified] No flight in the reservation may have status flying or landed (checked with get_reservation_details and get_flight_status). If any segment has been flown, the agent cannot help and a transfer is needed.

### cancel_reservation - cancel_reservation_eligibility (any)
- [data, verified] The reservation created time must be within the last 24 hours of the current time 2024-05-15 15:00:00 EST (checked with get_reservation_details).
- [data, verified] At least one flight in the reservation must have been cancelled by the airline (checked with get_flight_status).
- [data, verified] The reservation must be a business class flight (checked with get_reservation_details).
- [data, verified] The reservation must have travel insurance and the cancellation reason must be covered by insurance, which covers health or weather reasons.

### cancel_reservation - cancel_reservation_explicit_confirmation (all)
- [conversation, verified] The agent must list the reservation details being cancelled and the user must explicitly say yes to proceed, with the reservation_id mentioned in the agent message.

### get_reservation_details - get_reservation_details_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If it is not, ask the user for their user id and complete identity verification first.

### get_reservation_details - get_reservation_details_reservation_id_from_user_or_lookup (any)
- [conversation, verified] The reservation id must be stated by the user (or confirmed by the user as an id listed in their profile). If the user does not know it, use get_user_details to locate it instead of guessing.
- [data, verified] The reservation id must appear in the authenticated user's reservation list returned by get_user_details.

### get_reservation_details - get_reservation_details_reservation_belongs_to_user (all)
- [data, verified] The reservation id must be listed under the verified user's reservations. If it is not, do not look it up and tell the user the reservation cannot be found under their account.

### get_user_details - get_user_details_user_id_provided_by_user (all)
- [conversation, verified] The user_id argument must be grounded in what the user provided. Ask the user for their user id before calling get_user_details.

### get_user_details - get_user_details_only_for_authenticated_user (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id must be set) before get_user_details is called. Complete the identity step first.
- [conversation, verified] The user_id argument must equal the authenticated user id (ctx.verified_user_id). Do not look up other users' records.

### search_direct_flight - search_direct_flight_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If the user has not provided a user id, ask for it first and do not search.

### search_direct_flight - search_direct_flight_origin_from_user (all)
- [conversation, verified] The origin airport must be grounded in what the user said (or in a record looked up in this conversation). If not, ask the user for the origin before searching.

### search_direct_flight - search_direct_flight_destination_from_user (all)
- [conversation, verified] The destination airport must be grounded in what the user said (or in a record looked up in this conversation). If not, ask the user for the destination before searching.

### search_direct_flight - search_direct_flight_trip_type_asked (all)
- [llm, llm] The agent must ask whether the trip is one way or round trip before searching flights.

### search_onestop_flight - search_onestop_flight_user_authenticated (all)
- [conversation, verified] The agent must first obtain the user id from the user and verify it. Do not search until ctx.verified_user_id is established.

### search_onestop_flight - search_onestop_flight_route_from_user (all)
- [conversation, verified] The origin must be stated by the user. Ask the user for their origin city before searching.
- [conversation, verified] The destination must be stated by the user. Ask the user for their destination city before searching.
- [conversation, verified] The trip type (one way or round trip) must be provided by the user. Ask the user for the trip type before searching.

### send_certificate - send_certificate_user_authenticated (all)
- [conversation, verified] The user_id argument must equal the id established by the authentication step. If the user is not authenticated, verify their identity first.

### send_certificate - send_certificate_explicit_confirmation (all)
- [conversation, verified] The user must have explicitly said yes to the certificate amount and recipient described by the agent right before this call. Otherwise, list the details and ask for confirmation.

### send_certificate - send_certificate_only_when_user_asks (all)
- [conversation, verified] The user must have explicitly asked for compensation or a certificate. Do not proactively offer one.

### send_certificate - send_certificate_facts_confirmed (all)
- [llm, llm] The agent must have verified and confirmed the relevant facts (e.g. the cancellation or delay, the reservation details) with the user before offering the certificate.

### send_certificate - send_certificate_member_or_insurance_or_business_eligibility (any)
- [data, verified] The user's membership level must be silver or gold (checked via get_user_details).
- [data, verified] The relevant reservation must have travel insurance (checked via get_reservation_details).
- [data, verified] The relevant reservation must be a business cabin flight (checked via get_reservation_details).

### send_certificate - send_certificate_cancelled_flight_amount (all)
- [conversation, verified] The user must be complaining about cancelled flights in the reservation.
- [data, verified] The amount must equal 100 times the number of passengers on the reservation (checked via get_reservation_details).

### send_certificate - send_certificate_delayed_flight_amount (all)
- [conversation, verified] The user must be complaining about delayed flights in the reservation and wanting to change or cancel it.
- [data, verified] The reservation must already have been changed (update_reservation_flights) or cancelled (cancel_reservation) in this conversation before the certificate is sent.
- [data, verified] The amount must equal 50 times the number of passengers on the reservation (checked via get_reservation_details).

### transfer_to_human_agents - transfer_to_human_agents_authenticated_user (all)
- [conversation, verified] The user id must be verified first. If it is not, ask the user for their user id before transferring.

### transfer_to_human_agents - transfer_to_human_agents_scope_trigger (any)
- [conversation, verified] The user has explicitly asked to be transferred to a human agent.
- [llm, llm] Given the policy and the available tools, the request cannot be solved by the agent. Do not transfer if the request can be handled within policy.

### update_reservation_baggages - update_reservation_baggages_rule_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If it is not, ask the user for their user id before proceeding.

### update_reservation_baggages - update_reservation_baggages_rule_explicit_confirmation (all)
- [conversation, verified] The user must have explicitly said 'yes' to an agent message that lists the reservation id and the baggage update details (ctx.confirmation_mentions(reservation_id)). Otherwise, list the details and ask for confirmation.

### update_reservation_baggages - update_reservation_baggages_rule_own_reservation (all)
- [data, verified] The reservation_id must appear in the verified user's reservation list (checked via get_user_details and get_reservation_details). If not, do not update it.

### update_reservation_baggages - update_reservation_baggages_rule_no_bag_removal (all)
- [data, verified] total_baggages must be greater than or equal to the number of baggage items currently in the reservation (checked via get_reservation_details).

### update_reservation_baggages - update_reservation_baggages_rule_free_allowance (all)
- [data, verified] nonfree_baggages must equal total_baggages minus the sum of free checked bag allowances (regular: 0 basic economy, 1 economy, 2 business; silver: 1, 2, 3; gold: 2, 3, 4), based on the booking user's membership (get_user_details) and each passenger's cabin (get_reservation_details). Extra bags beyond the allowance cost 50 dollars each.

### update_reservation_baggages - update_reservation_baggages_rule_bags_needed (all)
- [llm, llm] The user must have asked for the additional checked bags. Do not add bags the user has not requested.

### update_reservation_baggages - update_reservation_baggages_rule_payment_in_profile (all)
- [data, verified] payment_id must match a payment method listed in the verified user's profile (checked via get_user_details).

### update_reservation_flights - update_reservation_flights_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If the user is not authenticated, ask the user for their user id first.
- [data, verified] The reservation_id must appear in the verified user's reservation list from get_user_details. Otherwise deny the change.

### update_reservation_flights - update_reservation_flights_explicit_confirmation (all)
- [conversation, verified] The user must have explicitly confirmed with 'yes' to an agent message that lists the reservation_id and the new flight details. If not, list the details and ask for confirmation.

### update_reservation_flights - update_reservation_flights_not_basic_economy (all)
- [data, verified] The reservation's current cabin must not be basic_economy (checked from get_reservation_details). Deny the flight change for basic economy reservations.

### update_reservation_flights - update_reservation_flights_same_origin_destination_trip_type (all)
- [data, verified] The origin and destination of the new flight segments must match the original reservation's origin and destination, and the trip type (one way or round trip) must be unchanged (checked from get_reservation_details and get_flight_status or flight search results).

### update_reservation_flights - update_reservation_flights_new_flights_available (all)
- [data, verified] Each flight_number and date in the flights argument must have status 'available' (checked with get_flight_status). Delayed, on time, or flying flights cannot be booked or switched to.

### update_reservation_flights - update_reservation_flights_cabin_change_rule (any)
- [data, verified] The cabin argument must equal the reservation's current cabin (checked from get_reservation_details).
- [data, verified] No flight in the reservation may have already been flown (status 'flying' or landed). Deny the cabin change if any segment has already been flown.

### update_reservation_flights - update_reservation_flights_payment_method_valid (all)
- [data, verified] The payment_id must exist in the verified user's payment methods from get_user_details. Otherwise ask the user to choose a payment method already in their profile.
- [data, verified] The payment_id must start with 'gift_card_' or 'credit_card_'. Travel certificates cannot be used for a flight change, and only one payment method may be given.
- [conversation, verified] The user must have provided or selected this payment_id (for example by naming it or saying yes to an agent message listing it). Do not choose a payment method on the user's behalf.

### update_reservation_passengers - update_reservation_passengers_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If the user has not provided and verified their user id, ask for it first.

### update_reservation_passengers - update_reservation_passengers_reservation_owned_by_user (all)
- [data, verified] The reservation_id must appear in the verified user's reservations (checked with get_user_details), and the reservation's user id must match the verified user id (checked with get_reservation_details). Otherwise deny the request.

### update_reservation_passengers - update_reservation_passengers_reservation_id_from_user (all)
- [conversation, verified] The reservation_id must be grounded in what the user provided or in a record looked up in this conversation. If it is not, ask the user for the reservation id or help locate it.

### update_reservation_passengers - update_reservation_passengers_count_unchanged (all)
- [data, verified] The length of the passengers array must equal the number of passengers currently on the reservation (checked with get_reservation_details). Adding or removing passengers is not allowed.

### update_reservation_passengers - update_reservation_passengers_details_from_user (all)
- [conversation, verified] Each passenger's first name, last name, and date of birth must have been provided by the user. If not, ask the user for them.

### update_reservation_passengers - update_reservation_passengers_explicit_confirmation (all)
- [conversation, verified] The user's latest message must be an explicit 'yes' to the passenger update the agent just described, and that description must mention the reservation_id. If not, list the action details and ask for confirmation.

### get_flight_status - get_flight_status_user_authenticated (all)
- [conversation, verified] The user id must be established through the authentication step (ctx.verified_user_id must be set) before calling get_flight_status. If it is not set, ask the user for their user id first.

### get_flight_status - get_flight_status_arguments_grounded (all)
- [conversation, verified] The flight_number argument must be a value the user provided or one retrieved from a record in this conversation (checked with ctx.user_mentioned). If not, ask the user for the flight number.
- [conversation, verified] The date argument must be a value the user provided or one retrieved from a record in this conversation (checked with ctx.user_mentioned). If not, ask the user for the flight date.
