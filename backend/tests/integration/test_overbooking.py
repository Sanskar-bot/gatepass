import threading
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import Engine, create_engine, func, select, text
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings
from app.db.tables import BookingRow, EventRow
from app.domain.errors import NotEnoughSeats
from app.domain.models import Event, EventCategory, Role, User
from app.repositories.bookings import SqlBookingRepository
from app.repositories.events import SqlEventRepository
from app.repositories.users import SqlUserRepository
from app.services.booking_service import BookingService
from tests.unit.fakes import FixedClock

NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)
SEATS = 5
ATTEMPTS = 20


@pytest.fixture
def committing_sessions(engine) -> Iterator[sessionmaker[Session]]:
    """Sessions that really commit, so parallel requests can see each other's writes."""
    # A pool larger than the number of threads, so none of them queues for a
    # connection and gets serialised by accident.
    parallel_engine: Engine = create_engine(
        Settings().test_database_url, pool_size=ATTEMPTS + 5, max_overflow=0
    )
    yield sessionmaker(bind=parallel_engine, expire_on_commit=False)
    with parallel_engine.begin() as connection:
        connection.execute(text("TRUNCATE bookings, events, users RESTART IDENTITY CASCADE"))
    parallel_engine.dispose()


def test_parallel_bookings_never_sell_more_seats_than_exist(committing_sessions):
    with committing_sessions() as session:
        user = SqlUserRepository(session).add(
            User(id=None, email="crowd@example.com", password_hash="x", role=Role.USER)
        )
        event = SqlEventRepository(session).add(
            Event(
                id=None,
                code="KOL-BOOKFAIR-0130",
                name="Kolkata Book Fair: Writers in Conversation",
                venue="Boipara Hall, Kolkata",
                category=EventCategory.CONFERENCE,
                starts_at=NOW + timedelta(days=10),
                ticket_price=Decimal("100.00"),
                seats_available=SEATS,
            )
        )
        session.commit()

    start_together = threading.Barrier(ATTEMPTS)
    outcomes: list[str] = []

    def try_to_book() -> None:
        with committing_sessions() as session:
            service = BookingService(
                SqlEventRepository(session), SqlBookingRepository(session), FixedClock(NOW)
            )
            start_together.wait()
            try:
                service.book(user_id=user.id, event_id=event.id, tickets=1)
                session.commit()
                outcomes.append("booked")
            except NotEnoughSeats:
                session.rollback()
                outcomes.append("sold out")

    threads = [threading.Thread(target=try_to_book) for _ in range(ATTEMPTS)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    with committing_sessions() as session:
        seats_left = session.scalar(select(EventRow.seats_available).where(EventRow.id == event.id))
        booking_rows = session.scalar(select(func.count()).select_from(BookingRow))
    assert (outcomes.count("booked"), seats_left, booking_rows) == (SEATS, 0, SEATS)
