# Gatepass

Gatepass is a small ticket booking system built for Incubyte's Event Ticket Booking System
TDD kata. People register, browse and search upcoming events, book tickets and cancel them;
admins add, edit and remove events and add seats. It is a FastAPI and Postgres backend with
a React frontend, styled like an old box-office counter: paper, ink, tickets with a tear-off
stub, and rubber stamps for HOUSE FULL, DOORS CLOSED and CANCELLED.

It is not deployed; everything below runs locally.

## Screenshots

| Events with filters | Booking confirmation | HOUSE FULL |
|---|---|---|
| ![Events page with search filters](docs/screenshots/events-with-filters.png) | ![A ticket card after booking 2 tickets](docs/screenshots/booking-confirmation.png) | ![A sold-out event with the HOUSE FULL stamp](docs/screenshots/house-full.png) |

| My bookings | Admin desk | Phone |
|---|---|---|
| ![A cancelled booking with its stamp](docs/screenshots/my-bookings-cancelled.png) | ![Admin desk showing a duplicate code error](docs/screenshots/admin-desk.png) | ![Events page at phone width](docs/screenshots/phone-events.png) |

The screenshots were taken by a Playwright script while it walked every flow in the running
app.

## Features

- **Accounts:** register and log in (JWT). Nobody can sign up as admin.
- **Events:** all upcoming events, soonest first, each shown as a ticket with category band,
  date, price, event code and seats left.
- **Search:** name and venue (part of the text, any case), category, a date range and a price
  range, combined with AND. Filters live in the URL, so a search survives a refresh and can be
  shared.
- **Booking:** pick a ticket count, see the live total, book. Book is disabled with a stamp
  when the event is sold out (HOUSE FULL) or has started (DOORS CLOSED).
- **My bookings:** newest first, with status and total. Cancel appears only while it is
  allowed, asks first, and returns the seats.
- **Admin:** create, edit and delete events, add seats. Editing cannot change seats; deleting
  an event that has bookings is refused with a clear message.
- **One error shape:** every API error is `{"error": {"code", "message", "fields"?}}`, and the
  UI shows each message next to the input it is about.

## How it's built

```mermaid
flowchart LR
  UI["React frontend<br/>pages, features, typed API client"] -->|JSON over HTTP| API
  subgraph Backend
    API["api/<br/>routes, schemas, error map, auth"] --> S["services/<br/>booking, event and auth rules"]
    S --> D["domain/<br/>models, errors, ports"]
    S --> R["repositories/<br/>SQLAlchemy, atomic updates"]
    R --> DB[("Postgres")]
    R -.implements.-> D
  end
```

The domain is plain Python dataclasses and errors with no framework imports. Services hold
the rules and talk to the database only through the ports in `domain/ports.py`, which the
unit tests fake in memory and the repositories implement with SQLAlchemy. The API layer is
the only place that knows about HTTP statuses.

Decisions worth reading first (all in [docs/decisions.md](docs/decisions.md)):

1. **[The overbooking fix](docs/decisions.md#the-overbooking-fix-one-conditional-update).**
   A test that fires 20 bookings at once at an event with 5 seats sold 6 to 11 tickets (7 on
   the first run) when seats were read, checked and written back. One conditional
   `UPDATE ... WHERE seats_available >= n` fixed it, and the same pattern stops a booking
   being cancelled twice.
2. **[Update cannot change seats](docs/decisions.md#update-cannot-change-seats-by-its-type).**
   Seats move only through bookings and add-seats, so an admin edit can never wipe out sold
   seats.
3. **[The token is a pointer, not a permission](docs/decisions.md#the-token-is-a-pointer-not-a-permission).**
   Each request reloads the user, so a demoted admin or deleted account loses access at once.
4. **[One login error](docs/decisions.md#wrong-password-and-unknown-email-give-the-same-error).**
   A wrong password and an unknown email give the same 401, so the form can't be used to find
   accounts.
5. **[Money is Decimal](docs/decisions.md#money-is-decimal-never-float)** in the backend, a
   string on the wire, and whole paise in the frontend's arithmetic.
6. **[An injected clock](docs/decisions.md#time-comes-from-an-injected-clock).** Rules like
   "the start time itself counts as started" are tested at an exact instant.

## Run it locally

You need Python 3.12, Node 22 or newer, and PostgreSQL 16 or newer.

### 1. Postgres

Either use a Postgres you already have, or start one in Docker on port 5433 (the port the
example settings use):

```sh
docker run -d --name gatepass-db -p 5433:5432 \
  -e POSTGRES_USER=gatepass -e POSTGRES_PASSWORD=gatepass -e POSTGRES_DB=gatepass postgres:16
docker exec gatepass-db createdb -U gatepass gatepass_test
```

With your own Postgres, create two databases, `gatepass` and `gatepass_test`, and put their
URLs in `backend/.env` (next step).

### 2. Backend (from `backend/`)

```sh
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # Windows: copy .env.example .env
alembic upgrade head
python -m app.seed                 # admin account + 9 demo events; safe to run twice
uvicorn app.main:app --reload      # http://localhost:8000, API docs at /docs
```

The seed creates the admin from `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env`. With the example
file that is **admin@gatepass.dev / change-this-admin-password** (local use only). Set
`JWT_SECRET` to a long random string anywhere that isn't your laptop.

### 3. Frontend (from `frontend/`, in a second terminal)

```sh
cd frontend
npm ci
cp .env.example .env               # VITE_API_URL=http://localhost:8000
npm run dev                        # http://localhost:5173
```

Register a new account to book, or log in as the admin to manage events. The 3-seat
"Chef's Table" event is there to show HOUSE FULL.

### Notes for Windows

This was built on Windows 11 without Docker, with a separate Postgres 18 cluster on port 5433
(`pg_ctl -D "%LOCALAPPDATA%\gatepass-pg\data" -o "-p 5433" start`). Smart App Control blocked
some unsigned native modules there, so locally SQLAlchemy runs without its C extensions and
psycopg uses the `libpq.dll` from the PostgreSQL install (put `C:\Program Files\PostgreSQL\18\bin`
on `PATH`). See "Local Postgres on Windows" in [docs/decisions.md](docs/decisions.md). On a
machine without that policy the normal install above just works.

## Tests

```sh
cd backend && pytest --cov=app        # unit, Postgres integration and API tests
cd frontend && npm test               # component and module tests (Vitest)
cd frontend && npm run lint && npm run build
```

Backend integration and API tests need `TEST_DATABASE_URL`; without it they are skipped with
a reason. The concurrency tests in `tests/integration/test_overbooking.py` really commit and
clean up after themselves.

Latest results, saved in full in [docs/test-report.txt](docs/test-report.txt) and
[docs/frontend-test-report.txt](docs/frontend-test-report.txt):

| Suite | Result | Coverage |
|---|---|---|
| Backend (pytest) | 149 passed | 99% of `app/` |
| Frontend (Vitest) | 39 passed in 10 files | 95% of lines |

GitHub Actions runs both on every push: ruff, a format check and pytest against a `postgres:16`
service for the backend, and oxlint, Vitest and the production build for the frontend.
