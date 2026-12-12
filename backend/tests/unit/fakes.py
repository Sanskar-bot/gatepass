from datetime import UTC, datetime, timedelta

from app.domain.models import Booking, BookingStatus, Event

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

    def update(self, event: Event) -> Event:
        self._items[event.id] = event
        return event

    def delete(self, event_id: int) -> None:
        self._items.pop(event_id, None)

    def get(self, event_id: int) -> Event | None:
        return self._items.get(event_id)

    def get_by_code(self, code: str) -> Event | None:
        return next((e for e in self._items.values() if e.code == code), None)

    def all(self) -> list[Event]:
        return list(self._items.values())

    def try_reserve_seats(self, event_id: int, tickets: int) -> bool:
        event = self._items.get(event_id)
        if event is None or event.seats_available < tickets:
            return False
        event.seats_available -= tickets
        return True

    def add_seats(self, event_id: int, seats: int) -> None:
        if event_id in self._items:
            self._items[event_id].seats_available += seats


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

    def try_mark_cancelled(self, booking_id: int) -> bool:
        booking = self._items.get(booking_id)
        if booking is None or booking.status != BookingStatus.CONFIRMED:
            return False
        booking.status = BookingStatus.CANCELLED
        return True

    def exists_for_event(self, event_id: int) -> bool:
        return any(b.event_id == event_id for b in self._items.values())

    def all(self) -> list[Booking]:
        return list(self._items.values())


class FixedClock:
    def __init__(self, current: datetime) -> None:
        self._current = current

    def now(self) -> datetime:
        return self._current

    def advance(self, delta: timedelta) -> None:
        self._current += delta
