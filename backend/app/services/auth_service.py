import re
from dataclasses import dataclass

from app.domain.errors import (
    DuplicateEmail,
    InvalidCredentials,
    InvalidEmail,
    InvalidPassword,
)
from app.domain.models import Role, User
from app.domain.ports import PasswordHasher, TokenIssuer, UserRepository

MIN_PASSWORD_LENGTH = 8
# bcrypt only looks at the first 72 bytes and bcrypt 5 refuses longer input.
MAX_PASSWORD_BYTES = 72
# Deliberately loose: one @, no spaces, a dot in the domain. Real validation is
# sending an email, which is out of scope here.
EMAIL_SHAPE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


@dataclass(frozen=True)
class LoginResult:
    user: User
    token: str


class AuthService:
    def __init__(
        self,
        users: UserRepository,
        hasher: PasswordHasher,
        tokens: TokenIssuer,
    ) -> None:
        self._users = users
        self._hasher = hasher
        self._tokens = tokens

    def register(self, *, email: str, password: str) -> User:
        """Create a user account with the default role."""
        _check_password(password)
        email = normalise_email(email)
        if not EMAIL_SHAPE.fullmatch(email):
            raise InvalidEmail("Enter an email address like name@example.com.")
        if self._users.get_by_email(email) is not None:
            raise DuplicateEmail("An account with this email already exists.")
        user = User(
            id=None,
            email=email,
            password_hash=self._hasher.hash(password),
            role=Role.USER,
        )
        return self._users.add(user)

    def login(self, *, email: str, password: str) -> LoginResult:
        """Check the credentials and return the user with a signed token."""
        user = self._users.get_by_email(normalise_email(email))
        # One error for both cases, so the login form can't be used to find
        # out which emails have accounts.
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise InvalidCredentials("Email or password is incorrect.")
        return LoginResult(user=user, token=self._tokens.issue(user))


def normalise_email(email: str) -> str:
    return email.strip().lower()


def _check_password(password: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise InvalidPassword(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
    if len(password.encode()) > MAX_PASSWORD_BYTES:
        raise InvalidPassword(f"Password must be at most {MAX_PASSWORD_BYTES} bytes long.")
