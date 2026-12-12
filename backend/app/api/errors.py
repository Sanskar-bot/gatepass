from app.domain import errors

# The only place that knows how domain errors become HTTP statuses.
STATUS_BY_ERROR: dict[type[errors.DomainError], int] = {}
