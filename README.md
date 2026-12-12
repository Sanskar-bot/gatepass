# Gatepass

Book tickets for concerts, talks, matches and plays. Built for the Incubyte TDD kata.

Work in progress: the backend is done; the frontend, screenshots and deployment come next.
Design decisions are in [docs/decisions.md](docs/decisions.md) and the latest test run is in
[docs/test-report.txt](docs/test-report.txt).

## Backend: run locally

You need Python 3.12 and PostgreSQL (16 or newer). Commands run from `backend/`.

1. Create a virtual environment and install the dependencies:

   ```sh
   cd backend
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements-dev.txt
   ```

2. Copy the settings and edit them:

   ```sh
   cp .env.example .env
   ```

   `DATABASE_URL` is the app's database, `TEST_DATABASE_URL` a separate one the tests may
   wipe. Set `JWT_SECRET` to a long random string, and `ADMIN_EMAIL` / `ADMIN_PASSWORD`
   for the seeded admin account.

3. Start Postgres and create the two databases, for example:

   ```sh
   createdb gatepass
   createdb gatepass_test
   ```

4. Create the tables and load the demo data (seeding twice is safe):

   ```sh
   alembic upgrade head
   python -m app.seed
   ```

5. Run the API at http://localhost:8000 (interactive docs at `/docs`):

   ```sh
   uvicorn app.main:app --reload
   ```

6. Run the tests and the linter:

   ```sh
   pytest
   ruff check .
   ```

   Integration and API tests need `TEST_DATABASE_URL`; without it they are skipped with a
   reason. CI runs everything against `postgres:16` on every push.

### Notes for the Windows dev machine this was built on

- Postgres runs as a separate user-owned cluster on port 5433. Start it after a reboot with
  `pg_ctl -D "%LOCALAPPDATA%\gatepass-pg\data" -o "-p 5433" -l "%LOCALAPPDATA%\gatepass-pg\server.log" start`.
- Smart App Control blocks unsigned native modules, so locally SQLAlchemy is installed
  without its C extensions and psycopg uses the `libpq.dll` from the PostgreSQL install.
  Put `C:\Program Files\PostgreSQL\18\bin` on `PATH` before running the app or tests.
  See "Local Postgres on Windows" in [docs/decisions.md](docs/decisions.md).
