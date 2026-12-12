class DomainError(Exception):
    code: str = "domain_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidTicketCount(DomainError):
    code: str = "invalid_ticket_count"


class EventNotFound(DomainError):
    code: str = "event_not_found"


class NotEnoughSeats(DomainError):
    code: str = "not_enough_seats"


class EventAlreadyStarted(DomainError):
    code: str = "event_already_started"


class BookingNotFound(DomainError):
    code: str = "booking_not_found"


class NotBookingOwner(DomainError):
    code: str = "not_booking_owner"


class BookingAlreadyCancelled(DomainError):
    code: str = "booking_already_cancelled"


class DuplicateEventCode(DomainError):
    code: str = "duplicate_event_code"


class EventInPast(DomainError):
    code: str = "event_in_past"


class InvalidTicketPrice(DomainError):
    code: str = "invalid_ticket_price"


class InvalidSeatCount(DomainError):
    code: str = "invalid_seat_count"


class EventHasBookings(DomainError):
    code: str = "event_has_bookings"


class InvalidSearchRange(DomainError):
    code: str = "invalid_search_range"


class DuplicateEmail(DomainError):
    code: str = "duplicate_email"


class InvalidPassword(DomainError):
    code: str = "invalid_password"


class InvalidEmail(DomainError):
    code: str = "invalid_email"


class InvalidCredentials(DomainError):
    code: str = "invalid_credentials"


class InvalidToken(DomainError):
    code: str = "invalid_token"


class NotAuthenticated(DomainError):
    code: str = "not_authenticated"


class AdminOnly(DomainError):
    code: str = "admin_only"
