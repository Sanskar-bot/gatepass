from dataclasses import dataclass
from datetime import timedelta

import jwt

from app.domain.errors import InvalidToken
from app.domain.models import Role, User
from app.domain.ports import Clock

ALGORITHM = "HS256"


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
        expires_at = self._clock.now() + self._lifetime
        payload = {"sub": str(user.id), "role": user.role.value, "exp": int(expires_at.timestamp())}
        return jwt.encode(payload, self._secret, algorithm=ALGORITHM)

    def decode(self, token: str) -> TokenClaims:
        try:
            # Expiry is checked against the injected clock, not pyjwt's wall clock.
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=[ALGORITHM],
                options={"verify_exp": False, "require": ["sub", "role", "exp"]},
            )
            claims = TokenClaims(user_id=int(payload["sub"]), role=Role(payload["role"]))
        except (jwt.InvalidTokenError, ValueError) as error:
            raise InvalidToken("Your session is not valid. Log in again.") from error
        if payload["exp"] <= self._clock.now().timestamp():
            raise InvalidToken("Your session has expired. Log in again.")
        return claims
