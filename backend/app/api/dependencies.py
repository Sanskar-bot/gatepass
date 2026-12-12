from collections.abc import Iterator
from datetime import timedelta
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.config import Settings
from app.domain.ports import Clock
from app.repositories.users import SqlUserRepository
from app.security.passwords import BcryptPasswordHasher
from app.security.tokens import JwtTokens
from app.services.auth_service import AuthService


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_clock(request: Request) -> Clock:
    return request.app.state.clock


def get_session(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as session:
        yield session


def get_auth_service(
    session: Annotated[Session, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> AuthService:
    tokens = JwtTokens(
        settings.jwt_secret, clock, timedelta(minutes=settings.token_lifetime_minutes)
    )
    return AuthService(
        SqlUserRepository(session), BcryptPasswordHasher(settings.bcrypt_rounds), tokens
    )
