from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import require_admin
from app.domain.models import User

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", status_code=201)
def create_event(admin: Annotated[User, Depends(require_admin)]) -> None:
    return None
