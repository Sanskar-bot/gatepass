from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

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
    errors.NotAuthenticated: 401,
    # 403: we know who you are, and the answer is no.
    errors.NotBookingOwner: 403,
    errors.AdminOnly: 403,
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


def error_body(code: str, message: str) -> dict:
    return {"error": {"code": code, "message": message}}


async def _http_error(request: Request, error: StarletteHTTPException) -> JSONResponse:
    if error.status_code == 404:
        message = f"No route matches {request.method} {request.url.path}."
    else:
        message = str(error.detail)
    code = HTTPStatus(error.status_code).phrase.lower().replace(" ", "_")
    return JSONResponse(error_body(code, message), status_code=error.status_code)


async def _domain_error(request: Request, error: errors.DomainError) -> JSONResponse:
    status = STATUS_BY_ERROR[type(error)]
    return JSONResponse(error_body(error.code, error.message), status_code=status)


async def _validation_error(request: Request, error: RequestValidationError) -> JSONResponse:
    fields = {}
    for problem in error.errors():
        # loc looks like ("body", "tickets") or ("query", "min_price").
        name = ".".join(str(part) for part in problem["loc"][1:]) or problem["loc"][0]
        fields.setdefault(name, problem["msg"])
    body = error_body("validation_error", "Some fields are missing or have the wrong type.")
    body["error"]["fields"] = fields
    return JSONResponse(body, status_code=422)


def install_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(errors.DomainError, _domain_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(StarletteHTTPException, _http_error)
