from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.tables import UserRow
from app.domain.errors import DuplicateEmail
from app.domain.models import Role, User
from app.repositories.integrity import violates


class SqlUserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> User:
        row = UserRow(email=user.email, password_hash=user.password_hash, role=user.role.value)
        try:
            with self._session.begin_nested():
                self._session.add(row)
        except IntegrityError as error:
            if violates(error, "uq_users_email"):
                raise DuplicateEmail("An account with this email already exists.") from error
            raise
        return _to_user(row)

    def get(self, user_id: int) -> User | None:
        row = self._session.get(UserRow, user_id)
        return None if row is None else _to_user(row)

    def get_by_email(self, email: str) -> User | None:
        row = self._session.scalars(select(UserRow).where(UserRow.email == email)).one_or_none()
        return None if row is None else _to_user(row)


def _to_user(row: UserRow) -> User:
    return User(id=row.id, email=row.email, password_hash=row.password_hash, role=Role(row.role))
