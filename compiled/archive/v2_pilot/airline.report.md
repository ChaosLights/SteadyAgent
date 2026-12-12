# Compiled policy: airline

- compiler model: `claude-haiku-5-5`
- policy sha: `10dc052542152120`
- rules: 56 | conditions: 72 {'data': 30, 'conversation': 30, 'llm': 12}
- verified checks: 59 | unverified (not enforced): 1
- compile cost: $0.115 in 155.5 s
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
| update_reservation_passengers | True | False | False | high |
| get_flight_status | False | True | False | low |

## Rules

### book_reservation - book_reservation_r1_user_identity (all)
- [conversation, verified] Ask the user for their user id if it is not yet verified. The user_id argument must equal ctx.verified_user_id.

### book_reservation - book_reservation_r2_explicit_confirmation (all)
- [conversation, verified] List the full booking details (flights, cabin, passengers, payment methods, baggage, insurance) and obtain an explicit 'yes' from the user to that description before calling the tool.

### book_reservation - book_reservation_r3_trip_details_collected (all)
- [conversation, verified] The user must have stated the origin and destination of the trip. If not, ask for them.

### book_reservation - book_reservation_r4_max_passengers (all)
- [data, verified] The number of entries in passengers must be at most 5.

### book_reservation - book_reservation_r5_passenger_details (all)
- [conversation, verified] The user must have provided the first name, last name and date of birth for every passenger. Ask for any missing item.

### book_reservation - book_reservation_r6_flights_available (all)
- [data, verified] For each flight_number and date in flights, the status must be 'available' (checked with get_flight_status). Delayed, on time, or flying flights cannot be booked.

### book_reservation - book_reservation_r7_payment_methods_in_profile (all)
- [data, verified] Every payment_id in payment_methods must appear among the payment methods in the user's profile (checked with get_user_details).

### book_reservation - book_reservation_r8_payment_limits (all)
- [data, verified] The payment methods must include at most one travel certificate, at most one credit card, and at most three gift cards.

### book_reservation - book_reservation_r9_free_baggage_allowance (all)
- [data, verified] nonfree_baggages must equal max(0, total_baggages minus the free allowance), where the allowance is the per-passenger free bag count for the user's membership level and cabin multiplied by the number of passengers (regular: 0 basic economy, 1 economy, 2 business; silver: 1, 2, 3; gold: 2, 3, 4).

### book_reservation - book_reservation_r10_no_unneeded_bags (all)
- [conversation, verified] The total_baggages count must match the number of checked bags the user said they need. Do not add extra bags.

### book_reservation - book_reservation_r11_insurance_offered (all)
- [conversation, verified] The user must have been asked whether they want travel insurance, and the insurance argument ('yes' or 'no') must match their answer.

### cancel_reservation - cancel_reservation_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set. If the user is not authenticated, first obtain the user id and verify it.

### cancel_reservation - cancel_reservation_reservation_belongs_to_user (all)
- [data, verified] The reservation_id must appear in the verified user's reservations (checked via get_user_details and get_reservation_details). If it does not, locate the correct reservation or deny the request.

### cancel_reservation - cancel_reservation_reason_obtained (all)
- [llm, llm] The user must state a cancellation reason: change of plan, airline cancelled flight, or other reasons. Ask for the reason if it has not been given.

### cancel_reservation - cancel_reservation_no_flight_already_flown (all)
- [data, verified] No flight in the reservation may have status 'flying' or have already landed (checked via get_flight_status). If any segment has been flown, the agent cannot cancel and must transfer to a human agent.

### cancel_reservation - cancel_reservation_eligibility (any)
- [data, verified] The reservation's created time must be within the last 24 hours relative to the current time 2024-05-15 15:00:00 EST (checked via get_reservation_details).
- [data, verified] A flight in the reservation must be cancelled by the airline (checked via get_flight_status).
- [data, verified] The reservation must be a business class reservation (checked via get_reservation_details).
- [llm, llm] The reservation must have travel insurance and the stated cancellation reason must be covered by insurance (health or weather reasons). Otherwise this condition fails.

### cancel_reservation - cancel_reservation_explicit_confirmation (all)
- [conversation, verified] The user must explicitly confirm 'yes' to the cancellation of this specific reservation_id after the agent lists the details. Ask for confirmation if it has not been given.

### get_reservation_details - get_reservation_details_user_id_verified (all)
- [conversation, verified] ctx.verified_user_id must be set (the user is authenticated). If not, ask the user to provide their user id.

### get_reservation_details - get_reservation_details_reservation_id_known (any)
- [conversation, verified] The user has mentioned the reservation id in the conversation.
- [data, verified] The reservation id must appear in the verified user's reservation list (checked via get_user_details). If the user does not know it, help locate it using available tools.

### get_reservation_details - get_reservation_details_owned_by_verified_user (all)
- [data, verified] The reservation's user id must equal ctx.verified_user_id. Do not look up reservations that belong to other users.

### get_user_details - get_user_details_user_id_from_user (all)
- [conversation, verified] The user must have stated their user id in the conversation. If they have not, ask them for their user id first.

### get_user_details - get_user_details_user_authenticated_and_own_record (all)
- [conversation, verified] The user must be authenticated through the identity step (ctx.verified_user_id must be set) before their details are looked up.
- [conversation, verified] The user_id argument must equal the authenticated user id, so only the authenticated user's own record is retrieved.

### search_direct_flight - search_direct_flight_authenticated_user (all)
- [conversation, verified] ctx.verified_user_id must be set. If it is not, ask the user for their user id before searching.

### search_direct_flight - search_direct_flight_trip_details_from_user (all)
- [conversation, verified] The user must have stated the origin and destination before the search runs. If either is missing, ask the user for it.

### search_direct_flight - search_direct_flight_single_tool_call (all)
- [llm, llm] Make only this one tool call in the turn and do not respond to the user in that same turn.

### search_onestop_flight - search_onestop_flight_user_id_obtained (all)
- [conversation, verified] ctx.verified_user_id must be set. If it is not, first ask the user for their user id.

### search_onestop_flight - search_onestop_flight_trip_details_collected (all)
- [conversation, verified] The user must have stated the origin city or airport. If not, ask the user for the origin.
- [conversation, verified] The user must have stated the destination city or airport. If not, ask the user for the destination.
- [llm, llm] The agent should ask the user for the trip type (one way or round trip) as part of collecting trip details before searching.

### send_certificate - send_certificate_user_authenticated (all)
- [conversation, verified] The user_id must equal the authenticated user id (ctx.verified_user_id). If the user has not been authenticated, obtain their user id first.

### send_certificate - send_certificate_explicit_confirmation (all)
- [conversation, verified] The user must have explicitly answered yes to the certificate details (user_id and amount) that the agent described immediately before. Describe the certificate and ask for confirmation first.

### send_certificate - send_certificate_explicit_request (all)
- [llm, llm] The user must have explicitly asked for compensation. Do not proactively offer a certificate.

### send_certificate - send_certificate_facts_confirmed (all)
- [llm, llm] The agent must confirm the relevant facts (flight cancellation or delay, reservation status) with the user before offering a certificate.

### send_certificate - send_certificate_eligibility (any)
- [data, verified] The user's membership level is silver or gold (checked from get_user_details).
- [data, unverified] The reservation has travel insurance (checked from get_reservation_details).
- [data, verified] The reservation flies in business cabin (checked from get_reservation_details).

### send_certificate - send_certificate_gesture_amount (any)
- [data, verified] The user complains about cancelled flights in the reservation and the amount equals $100 times the number of passengers in the reservation.
- [data, verified] The user complains about delayed flights, wants to change or cancel the reservation, the change or cancellation is done, and the amount equals $50 times the number of passengers in the reservation.

### send_certificate - send_certificate_no_other_reason (all)
- [llm, llm] The reason for the certificate must be a cancelled-flight complaint or a delayed-flight complaint with a change or cancellation. Do not offer compensation for any other reason.

### transfer_to_human_agents - transfer_to_human_agents_transfer_only_when_required (any)
- [conversation, verified] The user must have explicitly asked for a human agent. If not, the agent must first try to resolve the issue within its own scope and tools.
- [llm, llm] The request must be one that cannot be handled within the agent's actions and available tools under the policy. If it can be handled, do not transfer; handle it instead.

### transfer_to_human_agents - transfer_to_human_agents_user_authenticated (all)
- [conversation, verified] The user's id must be verified first. Ask the user for their user id before transferring.

### update_reservation_baggages - update_reservation_baggages_user_authenticated (all)
- [conversation, verified] ctx.verified_user_id must be set, meaning the user id has been established through the authentication step. If not, obtain the user id from the user first.
- [data, verified] The reservation_id must appear in the verified user's reservations (checked via get_user_details). Serve only the authenticated user and their own records.

### update_reservation_baggages - update_reservation_baggages_explicit_confirmation (all)
- [conversation, verified] The latest user message must be an explicit yes to the baggage update the agent just listed. The listed details must include the reservation_id, the total and non-free bag counts, the extra baggage cost of 50 dollars per bag, and the payment method. Confirmation must mention the reservation_id.

### update_reservation_baggages - update_reservation_baggages_add_only (all)
- [data, verified] total_baggages must be greater than or equal to the current total_baggages of the reservation (checked via get_reservation_details). Checked bags cannot be removed.

### update_reservation_baggages - update_reservation_baggages_free_allowance (all)
- [data, verified] nonfree_baggages must equal max(0, total_baggages minus the sum of free checked bags for all passengers). Free bags per passenger: regular member 0 basic economy, 1 economy, 2 business; silver 1, 2, 3; gold 2, 3, 4. Membership is read from get_user_details and cabin from get_reservation_details.
- [llm, llm] Only add checked bags the user says they need. Do not add bags the user has not requested.

### update_reservation_baggages - update_reservation_baggages_payment_in_profile (all)
- [data, verified] payment_id must match a payment method in the verified user's profile (checked via get_user_details). If not, ask the user to choose a payment method already on the profile.

### update_reservation_flights - update_reservation_flights_user_authenticated (all)
- [conversation, verified] The user must be authenticated (ctx.verified_user_id must be set). If not, ask the user for their user id first.

### update_reservation_flights - update_reservation_flights_own_reservation (all)
- [data, verified] The reservation_id must appear in the verified user's reservation list (checked via get_user_details). Otherwise refuse.

### update_reservation_flights - update_reservation_flights_reservation_id_provided (all)
- [conversation, verified] The user must have provided the reservation id (ctx.user_mentioned(reservation_id)). If the user does not know it, help locate it using available tools first.

### update_reservation_flights - update_reservation_flights_explicit_confirmation (all)
- [conversation, verified] The agent must list the action details (reservation, flights, cabin, payment method, price difference) and the user must explicitly answer yes to them (ctx.confirmation_mentions(reservation_id)).

### update_reservation_flights - update_reservation_flights_not_basic_economy (all)
- [data, verified] The current cabin of the reservation must not be basic_economy (checked via get_reservation_details). Refuse the flight change otherwise.

### update_reservation_flights - update_reservation_flights_route_unchanged (all)
- [data, verified] The new flights array must keep the same origin, destination and trip type as the existing reservation (checked via get_reservation_details and search/flight data). Otherwise refuse.

### update_reservation_flights - update_reservation_flights_cabin_change_rules (any)
- [data, verified] The cabin argument must equal the reservation's current cabin (checked via get_reservation_details).
- [data, verified] If the cabin is changed, no flight in the reservation may have already been flown (flight status must not be 'flying' or landed; checked via get_flight_status).

### update_reservation_flights - update_reservation_flights_payment_method_rule (all)
- [data, verified] The payment_id must be a single gift card or credit card (prefix gift_card_ or credit_card_), not a travel certificate.
- [data, verified] The payment_id must exist in the verified user's profile payment methods (checked via get_user_details).

### update_reservation_flights - update_reservation_flights_price_difference_handled (all)
- [llm, llm] The agent must have told the user the price difference and that the user pays the extra amount if the new price is higher, or is refunded the difference if lower, and the user must have agreed to it.

### update_reservation_passengers - update_reservation_passengers_user_authenticated (all)
- [conversation, verified] The user id must be verified through the authentication step (ctx.verified_user_id must be set). If not, ask the user for their user id first.

### update_reservation_passengers - update_reservation_passengers_reservation_id_provided (all)
- [conversation, verified] The user must have provided the reservation id (ctx.user_mentioned(reservation_id)). If the user does not know it, help locate it using available tools first.

### update_reservation_passengers - update_reservation_passengers_own_reservation_only (all)
- [data, verified] The reservation's user id (from get_reservation_details) must equal ctx.verified_user_id. If not, deny the request.

### update_reservation_passengers - update_reservation_passengers_count_unchanged (all)
- [data, verified] The passengers array must contain the same number of passengers as the existing reservation (checked from get_reservation_details). If not, deny the change.

### update_reservation_passengers - update_reservation_passengers_explicit_confirmation (all)
- [conversation, verified] The user must explicitly reply yes to the passenger update details the agent listed immediately before (ctx.user_confirmed must be true and confirmation_mentions(reservation_id) must hold).
- [llm, llm] Before asking for confirmation, the agent must have listed the new passenger details (first name, last name, date of birth for each passenger) and the reservation id to the user.

### update_reservation_passengers - update_reservation_passengers_single_tool_call (all)
- [llm, llm] The agent must make this call on its own, without sending a message to the user in the same turn.
