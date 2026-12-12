from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class EventCategory(StrEnum):
    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"
    OTHER = "other"


class BookingStatus(StrEnum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


@dataclass
class Event:
    id: int | None
    code: str
    name: str
    venue: str
    category: EventCategory
    starts_at: datetime
    ticket_price: Decimal
    seats_available: int

    def has_started(self, now: datetime) -> bool:
        # The start time itself already counts as started.
        return self.starts_at <= now


@dataclass(frozen=True)
class EventDetails:
    """What an admin can set on an event. Seats are left out on purpose."""

    code: str
    name: str
    venue: str
    category: EventCategory
    starts_at: datetime
    ticket_price: Decimal


@dataclass
class Booking:
    id: int | None
    user_id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: BookingStatus
