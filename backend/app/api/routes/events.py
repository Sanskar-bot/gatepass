from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from app.domain.models import User

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", status_code=201)
def create_event(user: Annotated[User, Depends(get_current_user)]) -> None:
    return None
