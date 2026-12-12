from collections.abc import Iterator
from datetime import timedelta
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import Settings
from app.domain.errors import AdminOnly, InvalidToken, NotAuthenticated
from app.domain.models import Role, User
from app.domain.ports import Clock
from app.repositories.bookings import SqlBookingRepository
from app.repositories.events import SqlEventRepository
from app.repositories.users import SqlUserRepository
from app.security.passwords import BcryptPasswordHasher
from app.security.tokens import JwtTokens
from app.services.auth_service import AuthService
from app.services.booking_service import BookingService
from app.services.event_service import EventService


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_clock(request: Request) -> Clock:
    return request.app.state.clock


def get_session(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as session:
        yield session


def get_tokens(
    settings: Annotated[Settings, Depends(get_settings)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> JwtTokens:
    lifetime = timedelta(minutes=settings.token_lifetime_minutes)
    return JwtTokens(settings.jwt_secret, clock, lifetime)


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


_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    tokens: Annotated[JwtTokens, Depends(get_tokens)],
    session: Annotated[Session, Depends(get_session)],
) -> User:
    if credentials is None:
        raise NotAuthenticated("Log in to continue.")
    claims = tokens.decode(credentials.credentials)
    # Reload the user so a role change or a deleted account applies at once,
    # instead of trusting the role baked into the token.
    user = SqlUserRepository(session).get(claims.user_id)
    if user is None:
        raise InvalidToken("Your session is not valid. Log in again.")
    return user


def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != Role.ADMIN:
        raise AdminOnly("Only admins can do this.")
    return user


def get_event_service(
    session: Annotated[Session, Depends(get_session)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> EventService:
    return EventService(SqlEventRepository(session), SqlBookingRepository(session), clock)


def get_booking_service(
    session: Annotated[Session, Depends(get_session)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> BookingService:
    return BookingService(SqlEventRepository(session), SqlBookingRepository(session), clock)
