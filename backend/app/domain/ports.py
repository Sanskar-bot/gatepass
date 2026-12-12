from datetime import datetime
from typing import Protocol

from app.domain.models import Booking, Event


class EventRepository(Protocol):
    def get(self, event_id: int) -> Event | None: ...

    def try_reserve_seats(self, event_id: int, tickets: int) -> bool: ...

    def release_seats(self, event_id: int, tickets: int) -> None: ...


class BookingRepository(Protocol):
    def add(self, booking: Booking) -> Booking: ...

    def get(self, booking_id: int) -> Booking | None: ...

    def try_mark_cancelled(self, booking_id: int) -> bool: ...


class Clock(Protocol):
    def now(self) -> datetime: ...
