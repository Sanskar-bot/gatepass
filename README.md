# Gatepass

[![Live demo](https://img.shields.io/badge/live%20demo-gatepass--three--pi.vercel.app-black?logo=vercel)](https://gatepass-three-pi.vercel.app)
[![CI](https://github.com/Sanskar-bot/gatepass/actions/workflows/ci.yml/badge.svg)](https://github.com/Sanskar-bot/gatepass/actions/workflows/ci.yml)
![Backend tests](https://img.shields.io/badge/backend-149%20tests%20%C2%B7%2099%25%20coverage-2e7d32)
![Frontend tests](https://img.shields.io/badge/frontend-39%20tests%20%C2%B7%2095%25%20coverage-2e7d32)
![Stack](https://img.shields.io/badge/stack-FastAPI%20%C2%B7%20Postgres%20%C2%B7%20React-555)

**Try it: [gatepass-three-pi.vercel.app](https://gatepass-three-pi.vercel.app)**

[![Recording of the live site: register, search, book 2 tickets, then cancel them from My bookings](docs/screenshots/live-demo.gif)](https://gatepass-three-pi.vercel.app)

<sub>Recorded on the deployed site with Playwright: register, search, book 2 tickets, cancel
them. The cancel gives the seats back, so the demo data stays as it was.</sub>

Gatepass is a small ticket booking system built for Incubyte's Event Ticket Booking System
TDD kata. People register, browse and search upcoming events, book tickets and cancel them;
admins add, edit and remove events and add seats. It is a FastAPI and Postgres backend with
a React frontend, styled like an old box-office counter: paper, ink, tickets with a tear-off
stub, and rubber stamps for HOUSE FULL, DOORS CLOSED and CANCELLED.

It is deployed on free hosting: the app at
**[gatepass-three-pi.vercel.app](https://gatepass-three-pi.vercel.app)** and the API at
[gatepass-api-bpbi.onrender.com](https://gatepass-api-bpbi.onrender.com/docs) (interactive docs
at `/docs`). Register an account to browse and book; the demo data has 9 events, including the
3-seat "Chef's Table" that shows HOUSE FULL.

> **The first request can take about 50 seconds.** The backend runs on Render's free plan,
> which sleeps after 15 minutes without traffic and wakes on the next request. After that it
> responds normally.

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

### What the stamps mean

```mermaid
stateDiagram-v2
  direction LR
  state "On sale" as OnSale
  state "HOUSE FULL" as Full
  state "DOORS CLOSED" as Closed
  [*] --> OnSale: admin creates event
  OnSale --> Full: last seat booked
  Full --> OnSale: a booking is cancelled<br/>or admin adds seats
  OnSale --> Closed: start time reached
  Full --> Closed: start time reached
  Closed --> [*]
```

```mermaid
stateDiagram-v2
  direction LR
  [*] --> Confirmed: book, if seats are left<br/>and the event has not started
  Confirmed --> Cancelled: owner cancels before the start,<br/>seats go back to the event
  Cancelled --> [*]
```

Only the person who made a booking can cancel it, and only once: a second cancel is refused
instead of returning the seats twice.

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
   being cancelled twice. The race and the fix, with one seat left and two buyers:

   ```mermaid
   sequenceDiagram
     participant A as Buyer A
     participant B as Buyer B
     participant DB as Postgres
     Note over A,DB: Before: read, check in Python, write back
     A->>DB: SELECT seats_available
     B->>DB: SELECT seats_available
     DB-->>A: 1
     DB-->>B: 1
     A->>DB: UPDATE seats_available = 0
     B->>DB: UPDATE seats_available = 0
     Note over A,DB: Both sold, 2 tickets for 1 seat, and the row still says 0
     Note over A,DB: After: one conditional UPDATE
     A->>DB: UPDATE ... -1 WHERE seats_available >= 1
     B->>DB: same UPDATE, waits for A's row lock
     DB-->>A: 1 row, booked
     DB-->>B: 0 rows, "Not enough seats left"
   ```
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

## Deployment

Three free services, one per layer:

```mermaid
flowchart LR
  B["Browser"] -->|static files| V["Vercel<br/>React build"]
  B -->|JSON over HTTPS| R["Render, Singapore<br/>FastAPI on uvicorn"]
  R -->|psycopg, TLS| N[("Neon, Singapore<br/>Postgres")]
  G["GitHub main"] -.auto-deploy.-> R
```

| Part | Host | How it is set up |
|---|---|---|
| Frontend | Vercel | Built from `frontend/` with `npm run build`. `VITE_API_URL` points at the API, and [frontend/vercel.json](frontend/vercel.json) rewrites every path to `index.html` so refreshing `/bookings` or `/admin` works. |
| Backend | Render (free web service) | Root directory `backend/`, build `pip install -r requirements.txt`, Python 3.12. It redeploys on every push to `main` and checks `/api/health`. |
| Database | Neon (free Postgres) | Same region as the API (Singapore). Unlike Render's free Postgres, it does not expire after 30 days. |

The backend's start command is:

```sh
alembic upgrade head && python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Render's free plan has no separate pre-deploy step, so migrations and the seed run on every
boot. Both are safe to repeat: Alembic skips migrations that already ran, and the seed only adds
what is missing.

Production settings are environment variables on Render, never committed:

| Variable | Production value |
|---|---|
| `DATABASE_URL` | Neon's pooled connection string, with the scheme changed to `postgresql+psycopg://` because the backend installs psycopg 3, not psycopg2 |
| `JWT_SECRET` | 64 random characters |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | the admin the seed creates, with a generated password (not the example one) |
| `CORS_ORIGINS` | a JSON list of the Vercel URLs, so only the deployed frontend can call the API from a browser |
| `PYTHON_VERSION` | `3.12.8` |

The API documents itself: FastAPI serves interactive docs for every route at
[/docs](https://gatepass-api-bpbi.onrender.com/docs).

![The live API docs listing the auth and events routes](docs/screenshots/api-docs.png)

No code changed for the deployment: [app/config.py](backend/app/config.py) already read every
setting from the environment, so the app went live exactly as it was tested.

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

## My AI Usage

I used AI heavily on this kata, and the git history shows exactly where. Every commit an agent
was involved in says what the agent wrote in its body and carries a `Co-authored-by` trailer.
Most commits are seconds or minutes apart because an agent wrote them in long unattended
runs. Each one still followed a real test run, and each red commit quotes the failure that
run printed.

### Tools

- **Claude on claude.ai** for planning: reading the kata and the FAQ, splitting the work into
  shifts, writing the prompts I gave the coding agent, and reviewing early commits. It wrote
  the Phase 0 setup on 11 Dec (those commits say "written with Claude") and the test for the
  first booking rule (`9a345f4`, "Test written by Claude in my planning chat").
- **Antigravity**, Google's agentic IDE, as the coding agent. The first agent sessions on
  12 Dec (15:18 to 15:55: line endings, `AGENTS.md`, the domain skeleton, the fakes) ran
  **Gemini 4 Hydrogen**; the agent named itself that way when I asked. The commits only record
  "Antigravity", since the trailer names the tool, not the model.
  Everything from the green step of booking rule 1 onward was written by **Claude Opus 5.5
  running inside Antigravity**, as `AGENTS.md` and each commit body say. Every Antigravity
  commit carries `Co-authored-by: Antigravity <AI@users.noreply.github.com>`.
- **Claude Code (Claude Opus 5.5)** for the deployment on 17 Dec. It chose the free hosts,
  created the Render service and the Vercel project through their CLI and API, set the
  production secrets and CORS, checked the live site end to end (health, login, events,
  register from the deployed origin) and wrote the Deployment section of this README. I logged
  in to each service and approved each step.

### How the work went

1. **Phase 0 (11 Dec):** the project setup, a health endpoint and CI, written quickly. A
   review then flagged two things: the test and the code landed 18 seconds apart (03:14:15
   and 03:14:33), and the "red" failed because `app.main` did not exist yet, an import
   failure rather than a failing assertion.
2. **Rules:** that review led to `AGENTS.md`. A red must fail on an assertion, a commit comes
   only straight after the test run that proves it, and history is never rewritten.
3. **First rule by hand:** the test for booking rule 1 came from my planning chat; I read it,
   ran it and committed the red.
4. **Backend, unattended (12 Dec):** the agent wrote 204 commits between 16:13 and 16:59:
   every remaining booking rule, cancellation, event rules, Postgres, auth, the API, the
   concurrency tests and the seed. It stopped only to ask for database details and how to
   credit itself, and sent me a report after each milestone.
5. **Frontend, unattended (13 Dec):** the foundation (client, auth, guards, login and
   register) in 20 commits between 15:42 and 15:48, then the events, bookings and admin pages
   test-first from 16:23, followed by a scripted browser walk-through of every flow.

### What I did

I wrote the plan and the rules, chose the stack and the box-office design direction, read the
milestone reports and `docs/decisions.md`, answered the agent's questions (database setup,
attribution), reviewed the frontend feature by feature, tested the flows by hand and asked for
changes where something was off.

### What AI got wrong or needed steering on

These are all in the history or in the saved chats:

- **Phase 0 TDD wasn't real TDD:** an import failure as the red, and test and code 18 seconds
  apart. This is what `AGENTS.md` was written to stop.
- **Attribution:** my first brief to the autonomous run told it to credit "Antigravity
  (Gemini)". The agent pointed out it was Claude Opus 5.5 running in Antigravity, and I chose
  accurate wording in the bodies with the Antigravity trailer kept.
- **Misquoted failures:** twice a red commit's body quoted a slightly wrong failure line. The
  agent noticed and corrected it in the next commit (`12118d3` → `6e1c991`, `ff8497e` →
  `baa46e8`) instead of rewriting history.
- **Wrong credit in one body:** commit `842c0bc` says its code passed "the rule 1 test
  Sanskar wrote". That is wrong; `9a345f4` is right that Claude wrote that test in my planning
  chat and I read and ran it. Left as it is, because history is not rewritten.
- **A leaked path:** a test report was pushed with a local Windows path in it (`d84ab34`),
  then fixed in `2f84626`.
- **Lint slipping into reds:** an unused import and a long line reached two red commits
  because a shell pipe hid the linter's exit code. Both were fixed in the following green
  commits, and the check was tightened.
- **Reds from the fakes:** two reds first failed inside the in-memory fakes (`KeyError`),
  not in the code under test. The fakes were changed to behave like SQL and the reds re-run.
- **Concurrency is hard to prove:** the double-cancel race never showed with 20 threads; it
  took 80 threads to fail reliably, which the commit says.
- **Found by the browser walk-through:** number inputs silently blocked out-of-range values,
  so the backend's "Not enough seats" never appeared. Fixed test-first in `2d29ab7` and
  `4341fdf`.
- **Environment:** my brief assumed Docker, which this machine doesn't have, and I had
  forgotten the local Postgres password. The agent set up a separate Postgres cluster
  instead and logged why.

### Reflection

I meant to write every rule test myself, but with the deadline close I let the agent work test-first under rules I set in AGENTS.md, and reviewed it at milestones. AI made a full backend and UI possible in two days, and its 20-thread test found a real bug I would not have thought of: 7 tickets sold for 5 seats, fixed with one atomic UPDATE. What I had to check myself was the process, not just the code: an early review showed my first test and fix landed 18 seconds apart with an ImportError as the "red", and the history only meant something after I set clear rules. I was tempted to slow the commits down so they looked more human, and decided an honest, fast history explained here is better than a faked one. Next time I would write the business-rule tests myself from start to finish and check each feature in the browser as it lands.

*(Drafted with Claude from my planning chat, checked and edited by me.)*

## AI chat history

The complete chat history for every AI session on this kata is in [prompts/](prompts/):
share links to the claude.ai planning chats and full copies of the Antigravity sessions,
redacted only for secrets, personal details and local paths.
