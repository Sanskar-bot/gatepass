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
