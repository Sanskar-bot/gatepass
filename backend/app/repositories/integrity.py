from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.errors import DomainError


@contextmanager
def unique_violation_as(session: Session, constraint: str, error: DomainError) -> Iterator[None]:
    """Run a write in a savepoint and raise `error` if it breaks `constraint`."""
    try:
        # The savepoint keeps the outer transaction usable if the write fails.
        with session.begin_nested():
            yield
    except IntegrityError as integrity_error:
        if _constraint_name(integrity_error) == constraint:
            raise error from integrity_error
        raise


def _constraint_name(error: IntegrityError) -> str | None:
    diag = getattr(error.orig, "diag", None)
    return getattr(diag, "constraint_name", None)
