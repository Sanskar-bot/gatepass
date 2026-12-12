from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.tables import UserRow
from app.domain.errors import DuplicateEmail
from app.domain.models import Role, User
from app.repositories.integrity import unique_violation_as


class SqlUserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> User:
        row = UserRow(email=user.email, password_hash=user.password_hash, role=user.role.value)
        duplicate = DuplicateEmail("An account with this email already exists.")
        with unique_violation_as(self._session, "uq_users_email", duplicate):
            self._session.add(row)
        return _to_user(row)

    def get(self, user_id: int) -> User | None:
        row = self._session.get(UserRow, user_id)
        return None if row is None else _to_user(row)

    def get_by_email(self, email: str) -> User | None:
        row = self._session.scalars(select(UserRow).where(UserRow.email == email)).one_or_none()
        return None if row is None else _to_user(row)


def _to_user(row: UserRow) -> User:
    return User(id=row.id, email=row.email, password_hash=row.password_hash, role=Role(row.role))
