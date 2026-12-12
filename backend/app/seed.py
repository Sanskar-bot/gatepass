from sqlalchemy.orm import Session

from app.domain.ports import PasswordHasher


def seed(
    session: Session, hasher: PasswordHasher, *, admin_email: str, admin_password: str
) -> None:
    """Create the admin account and the demo events, skipping any that exist."""
