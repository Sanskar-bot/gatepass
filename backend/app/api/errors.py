from app.domain import errors

# The only place that knows how domain errors become HTTP statuses.
STATUS_BY_ERROR: dict[type[errors.DomainError], int] = {
    # 400: the request is understood but breaks a rule about its values.
    errors.InvalidTicketCount: 400,
    errors.InvalidTicketPrice: 400,
    errors.InvalidSeatCount: 400,
    errors.InvalidSearchRange: 400,
    errors.EventInPast: 400,
    errors.InvalidEmail: 400,
    errors.InvalidPassword: 400,
    # 401: we don't know who you are.
    errors.InvalidCredentials: 401,
    errors.InvalidToken: 401,
    # 403: we know who you are, and the answer is no.
    errors.NotBookingOwner: 403,
    # 404
    errors.EventNotFound: 404,
    errors.BookingNotFound: 404,
    # 409: the request is valid, but the current state of things forbids it.
    errors.DuplicateEventCode: 409,
    errors.DuplicateEmail: 409,
    errors.NotEnoughSeats: 409,
    errors.EventAlreadyStarted: 409,
    errors.BookingAlreadyCancelled: 409,
    errors.EventHasBookings: 409,
}
