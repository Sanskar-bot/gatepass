from datetime import UTC, datetime

import pytest
from sqlalchemy import func, select

from app.db.tables import EventRow, UserRow
from app.domain.models import EventSearch, Role
from app.repositories.events import SqlEventRepository
from app.repositories.users import SqlUserRepository
from app.security.passwords import BcryptPasswordHasher
from app.seed import main, seed

BEFORE_ALL_EVENTS = datetime(2026, 12, 13, tzinfo=UTC)
hasher = BcryptPasswordHasher(rounds=4)


def run_seed(session):
    seed(session, hasher, admin_email="Admin@Gatepass.dev", admin_password="admin-pass-123")


def test_seed_creates_the_admin_and_upcoming_demo_events(session):
    run_seed(session)

    admin = SqlUserRepository(session).get_by_email("admin@gatepass.dev")
    assert admin is not None and admin.role == Role.ADMIN
    assert hasher.verify("admin-pass-123", admin.password_hash)
    events = SqlEventRepository(session).search(EventSearch(), BEFORE_ALL_EVENTS)
    assert len(events) >= 8
    assert any(event.seats_available == 3 for event in events)


def test_seeding_twice_adds_nothing(session):
    run_seed(session)
    run_seed(session)

    assert session.scalar(select(func.count()).select_from(UserRow)) == 1
    assert session.scalar(select(func.count()).select_from(EventRow)) >= 8
    codes = session.scalars(select(EventRow.code)).all()
    assert len(codes) == len(set(codes))


def test_the_seed_command_refuses_to_run_without_admin_credentials(monkeypatch):
    monkeypatch.setenv("ADMIN_EMAIL", "")
    monkeypatch.setenv("ADMIN_PASSWORD", "")

    with pytest.raises(SystemExit, match="Set ADMIN_EMAIL and ADMIN_PASSWORD"):
        main()
