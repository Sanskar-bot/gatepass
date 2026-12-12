from app.domain.models import User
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
        return None
