class BcryptPasswordHasher:
    def __init__(self, rounds: int = 12) -> None:
        self._rounds = rounds

    def hash(self, password: str) -> str:
        return password

    def verify(self, password: str, password_hash: str) -> bool:
        return False
