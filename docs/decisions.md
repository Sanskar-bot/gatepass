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

## `update` cannot change seats, by its type
`EventService.update` takes `EventDetails`, which has no seats field. Seats
move only through bookings and `add_seats`. If an admin could set seats to
100 while 30 were already booked, the booked seats would vanish. A
validation check could guard that too, but a type that cannot express it
can't be got wrong later.

## Event codes are trimmed and upper-cased
`" mum-indie-0118 "` and `"MUM-INDIE-0118"` are the same code. Normalising
once, before both the duplicate check and the save, means the unique index
in Postgres sees the same value the service compared.

## Any booking, even cancelled, blocks delete
Cancelled bookings are still a user's history and still reference the event.
Deleting the event would either break that reference or silently erase the
history. The admin can move or rename the event instead.

## Free events and zero seats are allowed
Price must be `>= 0`, so free meetups work. Create accepts 0 seats, so an
event can be listed before seats go on sale; `add_seats` needs at least 1,
because adding zero is always a mistake.

## Rows are not domain objects
`app/db/tables.py` holds SQLAlchemy rows; `app/domain/models.py` holds plain
dataclasses; the repositories map between them. Mapping the dataclasses
straight onto tables would save some code, but then the domain would import
SQLAlchemy and unit tests would drag the ORM along.

## Repository `update` never writes `seats_available`
The UPDATE lists the detail columns only. An admin edit that wrote back the
seat count it had read would silently undo any booking made between the read
and the write. `add_seats` increments in SQL (`seats_available + n`) for the
same reason.

## Unique violations become domain errors in a savepoint
The service checks for a duplicate code first, which gives a clear error in
the common case. Two admins can still pass that check at the same moment, so
the unique constraint has the last word. The write runs inside a savepoint,
and a violation of `uq_events_code` or `uq_users_email` (named through a
metadata naming convention) is raised as `DuplicateEventCode` or
`DuplicateEmail`. The outer transaction stays usable either way.

## Integration tests build the schema through Alembic
The test database is migrated down and up at the start of each run instead of
using `metadata.create_all`, so a broken migration fails the tests. Each test
then runs inside a transaction that is rolled back.

## Search escapes wildcards
Name and venue use `ILIKE` with autoescape, so a user searching "50%" gets
events with "50%" in the name, not everything starting with "50".

## Local Postgres on Windows
This machine has no Docker, and Smart App Control blocks unsigned native
modules. Locally, a separate user-owned Postgres 18 cluster runs on port 5433,
SQLAlchemy is installed without its C extensions, and psycopg uses its
pure-Python implementation with the signed `libpq.dll` from the PostgreSQL
install. CI and deployment use the normal binary wheels. None of this changes
the code.

## Wrong password and unknown email give the same error
Both raise `InvalidCredentials` with one message and one 401 body; a test
compares the two responses for equality. Separate errors would let anyone
check which emails have accounts. The remaining gap is timing: an unknown
email skips the bcrypt check and answers faster. With more time, verify
against a dummy hash in that branch too.

## Nobody can register as admin, by construction
`register` has no role parameter and the request model has no role field,
so `{"role": "admin"}` is dropped by validation. Admins come only from the
seed script. A check that rejects `role=admin` would also work, but a field
that does not exist can't be misused.

## `bcrypt` and `pyjwt` directly, not `passlib`
`passlib` is unmaintained and breaks with recent `bcrypt` releases. The two
small adapters (`BcryptPasswordHasher`, `JwtTokens`) are all the app needs.
bcrypt 5 refuses passwords over 72 bytes, so register rejects them up front,
counting UTF-8 bytes, not characters, so a Hindi password is measured
correctly.

## Token expiry uses the injected clock
pyjwt checks `exp` against the wall clock, so its own check is turned off and
`JwtTokens.decode` compares `exp` with `Clock.now()`. The first green run
proved the point: the test clock sat a day behind the wall clock and pyjwt
called a fresh token expired.

## The token is a pointer, not a permission
The JWT carries `sub`, `role` and `exp`, but `get_current_user` reloads the
user from the database on each request. A demoted admin or a deleted
account loses access at once instead of when the token expires. The cost is
one primary-key lookup per request.

## One error shape, mapped in one place
Every error is `{"error": {"code", "message"}}`, with `fields` for 422.
`STATUS_BY_ERROR` in `app/api/errors.py` is the only place that knows HTTP
statuses; the domain raises plain exceptions. A test walks every
`DomainError` subclass and fails if one is missing from the map, so a new
error can't silently become a 500.

## API times are UTC with an explicit offset
Postgres returns `timestamptz` in the server's zone (`+05:30` on the dev
machine, UTC in CI). Responses convert to UTC and print `+00:00`, so the
output doesn't depend on where the database runs. Requests must send an
offset; a naive "19:00" is rejected as ambiguous.

## The overbooking fix: one conditional UPDATE
`try_reserve_seats` started as the obvious code: load the event, check
`seats_available >= tickets` in Python, subtract, flush. A test with 20
threads, each with its own committing session and all released by one
`threading.Barrier`, booked 1 ticket each against 5 seats. It failed 5 runs
out of 5, selling 6 to 11 tickets. The seat count still read 0 every time,
because each request wrote back its own stale number, so the oversell was
invisible from the event row.

The fix is one statement:

    UPDATE events SET seats_available = seats_available - :n
    WHERE id = :id AND seats_available >= :n

It succeeds only when `rowcount == 1`. Postgres takes the row lock for the
UPDATE and re-checks the WHERE against the latest committed row after waiting,
so a request that no longer fits matches zero rows. Alternatives considered:
- `SELECT ... FOR UPDATE`: also correct, but two round trips and a lock held
  across Python code.
- SERIALIZABLE isolation: correct, but losers get serialization errors that
  need a retry loop.
- An application lock: breaks as soon as there are two app processes.
The `CHECK (seats_available >= 0)` constraint stays as a last line of
defence.

## Cancellation got the same fix, found the same way
`try_mark_cancelled` is `UPDATE bookings SET status = 'cancelled' WHERE id =
:id AND status = 'confirmed'`. Its concurrency test (one 2-ticket booking,
many threads cancelling at once) did not fail with 20 threads. At 80 it
failed 3 runs out of 5, with up to 4 cancels succeeding and the seats
returned 4 times. The test keeps 80 threads and also asserts that every
thread reported back, so a crashed thread can't pass unnoticed.

## `synchronize_session="fetch"` on the conditional updates
These UPDATEs bypass the ORM objects already loaded in the session (the
service loads the event before reserving). `"fetch"` uses `RETURNING` to
bring the new values into those objects, so a later read in the same request
doesn't see the stale count.

## Seed data uses fixed dates and skips what exists
The demo events sit on fixed dates in January and February 2027, so codes like
`MUM-INDIE-0118` match their dates. The seed looks each code up and adds only
the missing ones, and creates the admin only if the email is free, so running
it twice is safe. Admin credentials come from `ADMIN_EMAIL` and
`ADMIN_PASSWORD`, never from code. One event has 3 seats to demo sold-out,
and one is free to show a price of 0.

## CORS lists origins, never `*`
`CORS_ORIGINS` defaults to the Vite dev server. A test checks that another
origin gets no `Access-Control-Allow-Origin` header, so a wildcard can't creep
in later.

## Frontend data fetching: TanStack Query over a hand-rolled cache
Server state (events, bookings) goes through TanStack Query: loading and
error states, and refetching after a book or cancel, come for free and look
the same on every page. Under it sits a small typed `fetch` wrapper
(`src/api/client.ts`) that owns the parts worth testing: the error shape, the
bearer token and the 401 rule. A hand-written cache would be less code to
install, but more code to get right.

## The token lives in `localStorage`
Simple, and it survives a refresh. The cost is that any script injected into
the page could read it. An httpOnly cookie would close that hole, but needs
cookie auth, CSRF protection and same-site deployment on the backend, which
is more than a kata calls for. The risk is kept small by React escaping all
output and the app loading no third-party scripts.

## A 401 logs out only when a token was sent
Every 401 on a request that carried a token means the session died, so the
client logs out and the login page says why. A 401 without a token is a
wrong password, which the login form shows itself; logging out there would
replace the form's message with "your session ended".

## Rule errors land next to their input
The backend reports broken rules (`invalid_password`, `duplicate_email`,
`duplicate_event_code`, ...) as a code and a message, not as `fields`. A
small table in `src/api/formErrors.ts` maps those codes onto the input they
concern, so the message appears where the user is looking. Anything else
shows at the top of the form.

## Register logs straight in
After a successful register the app logs in with the same details and opens
the events. A separate login step would ask for what the user typed seconds
ago.

## oxlint instead of ESLint
The current Vite template ships oxlint. It covers the rules that matter here
(hooks, React refresh, TypeScript) with a five-line config, and runs fast
enough to be part of every test run.
