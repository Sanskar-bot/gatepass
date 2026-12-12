from datetime import UTC, datetime

from app.domain.models import Booking, Event

# The fixed "current time" every unit test runs at.
NOW = datetime(2026, 12, 11, 10, 0, tzinfo=UTC)


class InMemoryEventRepository:
    def __init__(self) -> None:
        self._items: dict[int, Event] = {}
        self._next_id = 1

    def add(self, event: Event) -> Event:
        event.id = self._next_id
        self._next_id += 1
        self._items[event.id] = event
        return event

    def get(self, event_id: int) -> Event | None:
        return self._items.get(event_id)

    def try_reserve_seats(self, event_id: int, tickets: int) -> bool:
        event = self._items.get(event_id)
        if event is None or event.seats_available < tickets:
            return False
        event.seats_available -= tickets
        return True


class InMemoryBookingRepository:
    def __init__(self) -> None:
        self._items: dict[int, Booking] = {}
        self._next_id = 1

    def add(self, booking: Booking) -> Booking:
        booking.id = self._next_id
        self._next_id += 1
        self._items[booking.id] = booking
        return booking

    def get(self, booking_id: int) -> Booking | None:
        return self._items.get(booking_id)

    def all(self) -> list[Booking]:
        return list(self._items.values())


class FixedClock:
    def __init__(self, current: datetime) -> None:
        self._current = current

    def now(self) -> datetime:
        return self._current
