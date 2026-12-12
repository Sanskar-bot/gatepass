from sqlalchemy.orm import Session

from app.domain.models import User


class SqlUserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: User) -> User:
        return user

    def get(self, user_id: int) -> User | None:
        return None

    def get_by_email(self, email: str) -> User | None:
        return None
