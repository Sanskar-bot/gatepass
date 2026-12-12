from dataclasses import dataclass
from datetime import timedelta

from app.domain.models import Role, User
from app.domain.ports import Clock


@dataclass(frozen=True)
class TokenClaims:
    user_id: int
    role: Role


class JwtTokens:
    def __init__(self, secret: str, clock: Clock, lifetime: timedelta) -> None:
        self._secret = secret
        self._clock = clock
        self._lifetime = lifetime

    def issue(self, user: User) -> str:
        return ""

    def decode(self, token: str) -> TokenClaims:
        return None
