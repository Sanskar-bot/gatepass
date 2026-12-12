from app.domain.models import Role, User


def test_register_stores_a_password_hash_and_the_user_role(auth_service, users):
    user = auth_service.register(email="asha@example.com", password="correct horse")

    expected = User(
        id=1, email="asha@example.com", password_hash="hashed:correct horse", role=Role.USER
    )
    assert user == expected
    assert users.all() == [expected]
