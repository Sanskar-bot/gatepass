from pydantic import BaseModel

from app.domain.models import Role, User


class Credentials(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    role: Role

    @classmethod
    def from_user(cls, user: User) -> "UserOut":
        return cls(id=user.id, email=user.email, role=user.role)


class LoginOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
