from app.domain.models import Role, User
from app.domain.ports import PasswordHasher, TokenIssuer, UserRepository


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
        user = User(
            id=None,
            email=normalise_email(email),
            password_hash=self._hasher.hash(password),
            role=Role.USER,
        )
        return self._users.add(user)


def normalise_email(email: str) -> str:
    return email.strip().lower()
