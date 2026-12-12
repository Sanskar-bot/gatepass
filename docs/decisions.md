# Design decisions

Short notes on choices that shaped the code: what was chosen, what else was on
the table, and why. Newest at the bottom.

## Time comes from an injected `Clock`
Services ask a `Clock` port for the current time instead of calling
`datetime.now()`. The alternative was patching `datetime` in tests, which is
brittle and hides the dependency. With a fixed clock, "the event starts exactly
now" is a plain test instead of a race against the wall clock.

## Money is `Decimal`, never `float`
Ticket prices and totals are `Decimal` in the domain and `Numeric(10, 2)` in
Postgres. `float` cannot hold 0.1 exactly, and a total that is off by a paisa
is a real bug in a booking system.

## The service never checks seats itself
`BookingService.book` calls `EventRepository.try_reserve_seats(event_id, tickets)`
and trusts the `bool` it returns. Checking `event.seats_available >= tickets` in
the service and then saving would be a read-then-write race. Pushing the check
into the repository lets the Postgres version do it as one atomic statement.

## Cancelling flips status with a conditional write
`BookingRepository.try_mark_cancelled` only moves a booking from confirmed to
cancelled and reports whether it did. Seats are released only when it says
yes. Reading the status and then writing it would let two cancel requests
for the same booking both return the seats.

## Someone else's booking is 403, not 404
`NotBookingOwner` maps to 403. Returning 404 would hide that the booking
exists, but booking ids are just numbers, and the kata asks for an
"owner only" rule; an honest "not yours" is easier to debug for the
frontend than a 404 that looks like a typo in the id.

## The start time itself counts as started
`Event.has_started` uses `<=`. An event at 19:00 can't be booked or cancelled
at 19:00:00. Picking one side of the boundary and testing it beats leaving
it to whichever comparison someone types first.
