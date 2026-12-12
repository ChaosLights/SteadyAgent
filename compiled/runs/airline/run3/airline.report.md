# Compiled policy: airline

- compiler model: `claude-haiku-5-5`
- policy sha: `10dc052542152120`
- rules: 61 | conditions: 84 {'data': 35, 'conversation': 42, 'llm': 7}
- verified checks: 77 | unverified (not enforced): 0
- compile cost: $0.124 in 183.3 s
- auth tools: {'get_user_details': 'arg:user_id'}

## Risk tiers

| tool | changes state | reversible | money | tier |
|---|---|---|---|---|
| book_reservation | True | True | True | high |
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
- [conversation, verified] The user must be authenticated, and the user_id must equal ctx.verified_user_id. Ask the user for their user id first if it is not verified.

### book_reservation - book_reservation_explicit_confirmation (all)
- [conversation, verified] The user must explicitly confirm 'yes' to the listed booking details (flights, passengers, cabin, payment, baggage, insurance) before the booking is made.

### book_reservation - book_reservation_trip_details_collected (all)
- [conversation, verified] The trip type (one way or round trip) must be stated by the user. Ask for it if missing.
- [conversation, verified] The origin and destination airports must be mentioned by the user. Ask for them if missing.

### book_reservation - book_reservation_flights_available (all)
- [data, verified] Each flight_number and date in flights must have status 'available' (checked with get_flight_status). Delayed, on time, or flying flights cannot be booked.

### book_reservation - book_reservation_passenger_limit (all)
- [data, verified] The passengers array must contain at most five passengers.

### book_reservation - book_reservation_passenger_details_collected (all)
- [conversation, verified] Each passenger's first name, last name, and date of birth must have been provided by the user. Ask for any missing values.

### book_reservation - book_reservation_payment_rules (all)
- [data, verified] The payment_methods must include at most one travel certificate, at most one credit card, and at most three gift cards.
- [data, verified] Every payment_id in payment_methods must belong to the user's profile (checked with get_user_details).

### book_reservation - book_reservation_baggage_allowance (all)
- [data, verified] nonfree_baggages must equal max(0, total_baggages minus the free allowance). The allowance is per passenger, based on the user's membership and the cabin: regular 0/1/2, silver 1/2/3, gold 2/3/4 for basic economy/economy/business. Check the membership level with get_user_details.
- [conversation, verified] The number of checked bags must be what the user requested. Do not add bags the user does not need.

### book_reservation - book_reservation_insurance_asked (all)
- [llm, llm] The agent must ask the user whether they want travel insurance ($30 per passenger) before booking, and set insurance to match the user's answer.

### cancel_reservation - cancel_reservation_user_verified (all)
- [conversation, verified] ctx.verified_user_id must be set, meaning the user has been authenticated. If not, ask the user for their user id and authenticate before cancelling.

### cancel_reservation - cancel_reservation_own_reservation (all)
- [data, verified] The user id on the reservation must equal the verified user id. If it does not, deny the request.

### cancel_reservation - cancel_reservation_reservation_id_provided (all)
- [conversation, verified] The reservation_id must be grounded in what the user provided. If the user does not know it, look it up using the user's details before cancelling.

### cancel_reservation - cancel_reservation_reason_obtained (all)
- [conversation, verified] The user must state a cancellation reason that is change of plan, airline cancelled flight, or other reasons. If no reason has been given, ask for it.

### cancel_reservation - cancel_reservation_no_flown_segment (all)
- [data, verified] No flight in the reservation may have status flying or landed (already flown). Check the flight statuses from get_reservation_details and get_flight_status. If any flight has been flown, do not cancel.

### cancel_reservation - cancel_reservation_eligibility (any)
- [data, verified] The reservation created time must be within 24 hours of the current time (2024-05-15 15:00:00 EST).
- [data, verified] The flight must be cancelled by the airline (check flight status from get_flight_status).
- [data, verified] The reservation must be a business class flight (cabin business).
- [data, verified] The reservation must have travel insurance, and the stated cancellation reason must be covered by insurance (health or weather reasons).

### cancel_reservation - cancel_reservation_explicit_confirmation (all)
- [conversation, verified] The user must explicitly say yes to an agent message describing the cancellation of this reservation_id. If not, list the details and ask for confirmation.

### get_reservation_details - get_reservation_details_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set (the user has been authenticated). If not, ask the user to provide their user id first.

### get_reservation_details - get_reservation_details_reservation_id_grounded (any)
- [conversation, verified] The reservation id must be the one the user provided in the conversation (ctx.user_mentioned(reservation_id)). If not, ask the user for it.
- [data, verified] If the user does not know the reservation id, locate it from the verified user's reservation list (get_user_details) before looking up details.

### get_reservation_details - get_reservation_details_owned_by_verified_user (all)
- [data, verified] The reservation_id must appear in the reservation numbers of the verified user's profile (checked via get_user_details). If not, do not look it up and tell the user it cannot be found on their account.

### get_user_details - get_user_details_user_id_from_user (all)
- [conversation, verified] The user_id must have been stated by the user (ask the user for their user id if they have not provided it).

### get_user_details - get_user_details_user_id_authenticated (all)
- [conversation, verified] The user_id must equal the verified user id established by the identity step (ctx.verified_user_id); authenticate the user first if it is None.

### search_direct_flight - search_direct_flight_user_authenticated (all)
- [conversation, verified] The agent must first obtain the user id from the user and verify it (ctx.verified_user_id must be set) before searching for flights.

### search_direct_flight - search_direct_flight_route_and_date_from_user (all)
- [conversation, verified] The origin must be a city or airport the user provided. If the user has not given one, ask for it first.
- [conversation, verified] The destination must be a city or airport the user provided. If the user has not given one, ask for it first.
- [conversation, verified] The travel date must be provided by the user. Do not assume a date.

### search_direct_flight - search_direct_flight_trip_type_known (all)
- [conversation, verified] The user must state the trip type (one way or round trip) before the agent searches. If it is unknown, ask the user for it.

### search_onestop_flight - search_onestop_flight_user_authenticated (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id must be set) before the search is run. Ask the user for their user id first.

### search_onestop_flight - search_onestop_flight_route_from_user (all)
- [conversation, verified] The origin and destination must be grounded in what the user said (ctx.user_mentioned(origin, destination)). If not, ask the user for the origin and destination cities.
- [llm, llm] Before searching, the agent must have asked the user for the trip type (one way or round trip).

### search_onestop_flight - search_onestop_flight_date_from_user (all)
- [conversation, verified] The travel date must be grounded in what the user said (ctx.user_mentioned(date)). If not, ask the user for the travel date.

### send_certificate - send_certificate_rule_authenticated_user (all)
- [conversation, verified] The user_id argument must equal the verified user id from the identity step (ctx.verified_user_id). If the user is not authenticated, first obtain and verify their user id.

### send_certificate - send_certificate_rule_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply 'yes' to a message in which the agent stated the certificate amount and recipient.

### send_certificate - send_certificate_rule_valid_reason (any)
- [conversation, verified] The user must have explicitly asked for compensation or a certificate.
- [conversation, verified] The user must have complained about cancelled flights in the reservation.
- [conversation, verified] The user must have complained about delayed flights and wants to change or cancel the reservation, and the change or cancellation must be done.

### send_certificate - send_certificate_rule_compensation_eligibility (any)
- [data, verified] The user's membership level must be silver or gold.
- [data, verified] The reservation must have travel insurance.
- [data, verified] The reservation must be for business class flights.

### send_certificate - send_certificate_rule_amount_cancelled_flights (all)
- [data, verified] The amount must equal 100 multiplied by the number of passengers in the reservation.

### send_certificate - send_certificate_rule_amount_delayed_flights (all)
- [data, verified] The amount must equal 50 multiplied by the number of passengers, and the reservation must already be changed or cancelled.

### send_certificate - send_certificate_rule_facts_confirmed (all)
- [llm, llm] Before offering the certificate, the agent must confirm the relevant facts (e.g., the cancellation or delay, the membership, insurance, or cabin) with the user.

### transfer_to_human_agents - transfer_to_human_agents_scope (any)
- [conversation, verified] The user must have explicitly asked for a human agent in the conversation. If not, do not transfer.
- [llm, llm] The user's request must be one that cannot be solved with the agent's allowed actions and available tools. If it can be solved within policy, handle it instead of transferring.
- [data, verified] The reservation must contain a flight segment that has already been flown (status flying or landed) when the request is a cancellation. Otherwise the agent should handle the request itself.

### transfer_to_human_agents - transfer_to_human_agents_user_authenticated (all)
- [conversation, verified] The user id must be verified (ctx.verified_user_id must be set). Ask the user for their user id first.

### update_reservation_baggages - update_reservation_baggages_rule_authenticated_owner (all)
- [conversation, verified] The user id must be verified through the authentication step (ctx.verified_user_id must be set). If not, obtain the user id from the user and authenticate first.
- [data, verified] The reservation_id must belong to the verified user's profile reservation numbers (checked via get_user_details). If not, do not update it.
- [conversation, verified] The reservation_id must be provided by the user or taken from a record looked up in this conversation. Do not invent it.

### update_reservation_baggages - update_reservation_baggages_rule_explicit_confirmation (all)
- [conversation, verified] The user's latest message must be an explicit 'yes' to the baggage update details the agent just listed. If not, list the details (reservation, total bags, non-free bags, payment method and fees) and ask for confirmation.
- [conversation, verified] The message the user said 'yes' to must mention the reservation_id being updated.

### update_reservation_baggages - update_reservation_baggages_rule_add_only (all)
- [data, verified] total_baggages must be greater than or equal to the current number of baggage items in the reservation (checked via get_reservation_details). If it would decrease, deny the request.

### update_reservation_baggages - update_reservation_baggages_rule_nonfree_count (all)
- [data, verified] nonfree_baggages must equal max(0, total_baggages minus the sum of free checked bag allowances for all passengers), where the allowance depends on the user's membership level (regular/silver/gold) and each passenger's cabin (basic economy/economy/business) as listed in the policy. Recompute and correct the value if it does not match.

### update_reservation_baggages - update_reservation_baggages_rule_only_needed_bags (all)
- [llm, llm] The number of bags being added must reflect what the user actually requested. Do not add extra bags on the agent's own initiative; confirm the count with the user if unclear.

### update_reservation_baggages - update_reservation_baggages_rule_payment_in_profile (all)
- [data, verified] payment_id must match a payment method stored in the verified user's profile (checked via get_user_details). If not, ask the user to choose one of the profile's payment methods.
- [conversation, verified] The payment_id must be chosen by the user (or be a value the user has agreed to in a listed confirmation). Do not invent it.

### update_reservation_flights - update_reservation_flights_user_authenticated (all)
- [conversation, verified] The user must first be authenticated with their user id. Ask for the user id before modifying the flights.

### update_reservation_flights - update_reservation_flights_own_reservation (all)
- [data, verified] The reservation_id must appear in the verified user's reservations (checked via get_user_details and get_reservation_details). Only modify the authenticated user's own reservations.

### update_reservation_flights - update_reservation_flights_explicit_confirmation (all)
- [conversation, verified] List the new flight details and obtain an explicit 'yes' from the user before calling the tool.

### update_reservation_flights - update_reservation_flights_basic_economy_not_modifiable (all)
- [data, verified] The current reservation cabin must not be basic_economy. Basic economy flights cannot be modified; explain this to the user and do not call the tool.

### update_reservation_flights - update_reservation_flights_trip_core_unchanged (all)
- [data, verified] The new flights list must keep the same origin, destination and trip type as the original reservation (checked from the flight records).

### update_reservation_flights - update_reservation_flights_new_flights_bookable (all)
- [data, verified] Each new flight segment's status on its date must be 'available' (not delayed, on time, or flying). Check via get_flight_status and search results.

### update_reservation_flights - update_reservation_flights_cabin_change_not_flown (any)
- [data, verified] The requested cabin must equal the reservation's current cabin, so no cabin change is made.
- [data, verified] No flight segment in the reservation has already been flown (checked via get_flight_status). If one has, the cabin cannot be changed.

### update_reservation_flights - update_reservation_flights_cabin_consistent (all)
- [data, verified] The single cabin value supplied applies to every flight segment in the reservation; do not change cabin for only one segment.

### update_reservation_flights - update_reservation_flights_full_flight_list (all)
- [llm, llm] The flights argument must include all segments of the reservation, including unchanged ones. Kept segments keep their original prices and are not repriced.

### update_reservation_flights - update_reservation_flights_payment_method (all)
- [data, verified] The payment_id must exist in the verified user's profile and must be a gift_card or credit_card id (not a certificate).
- [conversation, verified] The user must have chosen this payment method; ask the user which gift card or credit card to use.

### update_reservation_flights - update_reservation_flights_price_difference (all)
- [llm, llm] Before the change, tell the user any price difference for the new flights; kept segments are not repriced at current prices.

### update_reservation_passengers - update_reservation_passengers_authenticated_user (all)
- [conversation, verified] ctx.verified_user_id must be set (the user has been authenticated). If not, ask the user to provide their user id.

### update_reservation_passengers - update_reservation_passengers_own_reservation (all)
- [data, verified] The reservation_id must appear in the reservation numbers of the verified user's profile (checked via get_user_details).

### update_reservation_passengers - update_reservation_passengers_reservation_id_identified (all)
- [data, verified] The reservation_id must be provided by the user or found through get_user_details. If the user does not know it, locate it with the available tools.

### update_reservation_passengers - update_reservation_passengers_count_unchanged (all)
- [data, verified] The length of the passengers array must equal the number of passengers currently on the reservation (checked via get_reservation_details).

### update_reservation_passengers - update_reservation_passengers_required_fields (all)
- [data, verified] Every passenger object must include first_name, last_name, and dob, with dob in YYYY-MM-DD format.

### update_reservation_passengers - update_reservation_passengers_details_from_user (all)
- [conversation, verified] The first name, last name, and date of birth for each passenger must have been provided by the user in the conversation.

### update_reservation_passengers - update_reservation_passengers_explicit_confirmation (all)
- [conversation, verified] The user must have explicitly said yes to the listed passenger update details before the call is made. If not, list the changes and ask for confirmation.

### get_flight_status - get_flight_status_grounded_args (all)
- [conversation, verified] The flight_number argument must be a value the user provided or one returned by a tool in this conversation (check with ctx.user_mentioned). If not, ask the user for the flight number.
- [conversation, verified] The date argument must be a value the user provided or one returned by a tool in this conversation (check with ctx.user_mentioned). If not, ask the user for the flight date.
