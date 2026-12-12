from sqlalchemy.orm import Session

from app.domain.models import Event


class SqlEventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, event: Event) -> Event:
        return event

    def get(self, event_id: int) -> Event | None:
        return None
