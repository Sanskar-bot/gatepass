def test_unknown_route_uses_the_error_shape(client):
    response = client.get("/api/nothing-here")

    assert response.status_code == 404
    assert response.json() == {
        "error": {"code": "not_found", "message": "No route matches GET /api/nothing-here."}
    }


def test_a_malformed_body_is_a_422_with_the_bad_fields(client):
    response = client.post("/api/auth/register", json={"email": 42})

    assert response.status_code == 422
    assert response.json() == {
        "error": {
            "code": "validation_error",
            "message": "Some fields are missing or have the wrong type.",
            "fields": {
                "email": "Input should be a valid string",
                "password": "Field required",
            },
        }
    }
