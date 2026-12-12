from datetime import timedelta

import jwt
import pytest

from app.domain.errors import InvalidToken
from app.domain.models import Role, User
from app.security.tokens import JwtTokens, TokenClaims
from tests.unit.fakes import NOW, FixedClock

SECRET = "test-secret-that-is-long-enough-for-hs256"
LIFETIME = timedelta(hours=2)
USER = User(id=7, email="asha@example.com", password_hash="x", role=Role.ADMIN)


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(NOW)


@pytest.fixture
def tokens(clock) -> JwtTokens:
    return JwtTokens(SECRET, clock, LIFETIME)


def test_issue_puts_sub_role_and_exp_in_the_token_and_decode_reads_them(tokens):
    token = tokens.issue(USER)

    assert tokens.decode(token) == TokenClaims(user_id=7, role=Role.ADMIN)
    payload = jwt.decode(token, SECRET, algorithms=["HS256"], options={"verify_exp": False})
    assert payload == {"sub": "7", "role": "admin", "exp": int((NOW + LIFETIME).timestamp())}


@pytest.mark.parametrize(
    "time_passed", [LIFETIME, LIFETIME + timedelta(days=1)], ids=["exactly-at-exp", "a-day-later"]
)
def test_decode_rejects_an_expired_token(tokens, clock, time_passed):
    token = tokens.issue(USER)
    clock.advance(time_passed)

    with pytest.raises(InvalidToken):
        tokens.decode(token)


def _signed(payload: dict, secret: str = SECRET) -> str:
    return jwt.encode(payload, secret, algorithm="HS256")


EXP = int((NOW + LIFETIME).timestamp())


@pytest.mark.parametrize(
    "token",
    [
        "not-a-jwt",
        _signed(
            {"sub": "7", "role": "admin", "exp": EXP}, secret="someone-elses-secret-key-32-bytes"
        ),
        jwt.encode({"sub": "7", "role": "admin", "exp": EXP}, None, algorithm="none"),
        _signed({"role": "admin", "exp": EXP}),
        _signed({"sub": "7", "role": "superuser", "exp": EXP}),
    ],
    ids=["garbage", "wrong-secret", "alg-none", "no-sub", "unknown-role"],
)
def test_decode_rejects_a_token_it_cannot_trust(tokens, token):
    with pytest.raises(InvalidToken):
        tokens.decode(token)
