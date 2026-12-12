from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from app.domain.errors import InvalidSearchRange


class EventCategory(StrEnum):
    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"
    OTHER = "other"


class Role(StrEnum):
    USER = "user"
    ADMIN = "admin"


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


@dataclass(frozen=True)
class EventSearch:
    """Filters for finding upcoming events. Every field is optional."""

    name: str | None = None
    venue: str | None = None
    category: EventCategory | None = None
    starts_from: datetime | None = None
    starts_to: datetime | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None

    def __post_init__(self) -> None:
        if _back_to_front(self.starts_from, self.starts_to):
            raise InvalidSearchRange("The start of the date range is after its end.")
        if _back_to_front(self.min_price, self.max_price):
            raise InvalidSearchRange("The minimum price is above the maximum price.")


def _back_to_front(low: object, high: object) -> bool:
    return low is not None and high is not None and low > high


@dataclass
class Booking:
    id: int | None
    user_id: int
    event_id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: BookingStatus

    def can_be_cancelled(self, event: Event, now: datetime) -> bool:
        return self.status == BookingStatus.CONFIRMED and not event.has_started(now)


@dataclass
class User:
    id: int | None
    email: str
    password_hash: str
    role: Role
