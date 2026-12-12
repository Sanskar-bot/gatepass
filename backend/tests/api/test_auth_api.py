def register(client, email="asha@example.com", password="correct horse"):
    return client.post("/api/auth/register", json={"email": email, "password": password})


def test_register_creates_a_user_without_exposing_the_hash(client):
    response = register(client, email=" Asha@Example.com ")

    assert response.status_code == 201
    body = response.json()
    assert body == {"id": body["id"], "email": "asha@example.com", "role": "user"}


def test_register_with_a_used_email_is_a_409_in_the_error_shape(client):
    register(client, email="asha@example.com")

    response = register(client, email="ASHA@example.com")

    assert response.status_code == 409
    assert response.json() == {
        "error": {
            "code": "duplicate_email",
            "message": "An account with this email already exists.",
        }
    }


def test_register_ignores_an_attempt_to_sign_up_as_admin(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "sneaky@example.com", "password": "correct horse", "role": "admin"},
    )

    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_login_returns_a_bearer_token_and_the_user(client):
    user = register(client).json()

    response = client.post(
        "/api/auth/login", json={"email": "asha@example.com", "password": "correct horse"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"].count(".") == 2
    assert body["user"] == user


def test_login_failures_are_the_same_401_for_any_wrong_detail(client):
    register(client)
    wrong_password = client.post(
        "/api/auth/login", json={"email": "asha@example.com", "password": "not the one"}
    )
    unknown_email = client.post(
        "/api/auth/login", json={"email": "nobody@example.com", "password": "correct horse"}
    )

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()
