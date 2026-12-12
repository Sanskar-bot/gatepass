from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_auth_service, get_session
from app.api.schemas import Credentials, UserOut
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(
    body: Credentials,
    auth: Annotated[AuthService, Depends(get_auth_service)],
    session: Annotated[Session, Depends(get_session)],
) -> UserOut:
    user = auth.register(email=body.email, password=body.password)
    session.commit()
    return UserOut.from_user(user)
