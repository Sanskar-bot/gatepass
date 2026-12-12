from collections.abc import Callable
from datetime import timedelta
from decimal import Decimal

import pytest

from app.domain.models import Event, EventCategory
from app.services.auth_service import AuthService
from app.services.booking_service import BookingService
from app.services.event_service import EventService
from tests.unit.fakes import (
    NOW,
    FakePasswordHasher,
    FakeTokenIssuer,
    FixedClock,
    InMemoryBookingRepository,
    InMemoryEventRepository,
    InMemoryUserRepository,
)


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(NOW)


@pytest.fixture
def events() -> InMemoryEventRepository:
    return InMemoryEventRepository()


@pytest.fixture
def bookings() -> InMemoryBookingRepository:
    return InMemoryBookingRepository()


@pytest.fixture
def service(
    events: InMemoryEventRepository,
    bookings: InMemoryBookingRepository,
    clock: FixedClock,
) -> BookingService:
    return BookingService(events, bookings, clock)


@pytest.fixture
def event_service(
    events: InMemoryEventRepository,
    bookings: InMemoryBookingRepository,
    clock: FixedClock,
) -> EventService:
    return EventService(events, bookings, clock)


@pytest.fixture
def users() -> InMemoryUserRepository:
    return InMemoryUserRepository()


@pytest.fixture
def auth_service(users: InMemoryUserRepository) -> AuthService:
    return AuthService(users, FakePasswordHasher(), FakeTokenIssuer())


@pytest.fixture
def make_event(events: InMemoryEventRepository) -> Callable[..., Event]:
    def _make_event(
        seats: int = 10,
        price: str = "500.00",
        starts_in: timedelta = timedelta(days=7),
        code: str = "EVT-001",
    ) -> Event:
        event = Event(
            id=None,
            code=code,
            name="Test Event",
            venue="Test Venue",
            category=EventCategory.CONCERT,
            starts_at=NOW + starts_in,
            ticket_price=Decimal(price),
            seats_available=seats,
        )
        return events.add(event)

    return _make_event
