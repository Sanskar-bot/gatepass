from datetime import UTC, datetime
from decimal import Decimal

import pytest

from app.domain.models import Booking, BookingStatus, Event, EventCategory, Role, User
from app.repositories.bookings import SqlBookingRepository
from app.repositories.events import SqlEventRepository
from app.repositories.users import SqlUserRepository

BOOKED_AT = datetime(2027, 1, 2, 9, 15, tzinfo=UTC)


@pytest.fixture
def bookings(session) -> SqlBookingRepository:
    return SqlBookingRepository(session)


@pytest.fixture
def user(session) -> User:
    return SqlUserRepository(session).add(
        User(id=None, email="ravi@example.com", password_hash="x", role=Role.USER)
    )


@pytest.fixture
def event(session) -> Event:
    return SqlEventRepository(session).add(
        Event(
            id=None,
            code="AMD-RANJI-0125",
            name="Ranji Trophy: Gujarat v Mumbai",
            venue="Narendra Modi Stadium, Ahmedabad",
            category=EventCategory.SPORTS,
            starts_at=datetime(2027, 1, 25, 4, 0, tzinfo=UTC),
            ticket_price=Decimal("250.00"),
            seats_available=500,
        )
    )


def new_booking(user: User, event: Event, **changes) -> Booking:
    fields = {
        "id": None,
        "user_id": user.id,
        "event_id": event.id,
        "tickets": 2,
        "total_price": Decimal("500.00"),
        "booked_at": BOOKED_AT,
        "status": BookingStatus.CONFIRMED,
    }
    return Booking(**(fields | changes))


def test_add_then_get_returns_the_same_booking(bookings, user, event):
    saved = bookings.add(new_booking(user, event))

    assert bookings.get(saved.id) == new_booking(user, event, id=saved.id)


def test_try_mark_cancelled_cancels_a_confirmed_booking_once(bookings, user, event):
    saved = bookings.add(new_booking(user, event))

    assert bookings.try_mark_cancelled(saved.id) is True
    assert bookings.get(saved.id).status == BookingStatus.CANCELLED
    assert bookings.try_mark_cancelled(saved.id) is False


def test_exists_for_event_sees_any_booking(bookings, user, event):
    assert bookings.exists_for_event(event.id) is False

    bookings.add(new_booking(user, event, status=BookingStatus.CANCELLED))

    assert bookings.exists_for_event(event.id) is True
