def test_unknown_route_uses_the_error_shape(client):
    response = client.get("/api/nothing-here")

    assert response.status_code == 404
    assert response.json() == {
        "error": {"code": "not_found", "message": "No route matches GET /api/nothing-here."}
    }
