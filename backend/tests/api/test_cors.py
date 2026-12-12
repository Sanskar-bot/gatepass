def preflight(client, origin: str):
    return client.options(
        "/api/events",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )


def test_the_configured_frontend_origin_is_allowed(client):
    response = preflight(client, "http://localhost:5173")

    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_other_origins_are_not_allowed(client):
    response = preflight(client, "https://evil.example.com")

    assert "access-control-allow-origin" not in response.headers
