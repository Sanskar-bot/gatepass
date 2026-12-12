import re

from app.domain.errors import DuplicateEmail, InvalidEmail, InvalidPassword
from app.domain.models import Role, User
from app.domain.ports import PasswordHasher, TokenIssuer, UserRepository

MIN_PASSWORD_LENGTH = 8
# Deliberately loose: one @, no spaces, a dot in the domain. Real validation is
# sending an email, which is out of scope here.
EMAIL_SHAPE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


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
        if len(password) < MIN_PASSWORD_LENGTH:
            raise InvalidPassword(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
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


def normalise_email(email: str) -> str:
    return email.strip().lower()
