from datetime import datetime
from typing import Protocol

from app.domain.models import Booking, Event


class EventRepository(Protocol):
    def get(self, event_id: int) -> Event | None: ...

    def try_reserve_seats(self, event_id: int, tickets: int) -> bool: ...


class BookingRepository(Protocol):
    def add(self, booking: Booking) -> Booking: ...

    def get(self, booking_id: int) -> Booking | None: ...


class Clock(Protocol):
    def now(self) -> datetime: ...
