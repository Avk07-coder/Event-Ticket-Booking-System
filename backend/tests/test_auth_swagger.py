"""JWT bearer enforcement and its OpenAPI (Swagger) description."""
from datetime import datetime, timedelta, timezone

import pytest
from jose import jwt

from app.main import app
from app.security import ALGORITHM, SECRET_KEY
from conftest import create_admin, register_and_login

PROTECTED = [
    ("get", "/api/events"), ("get", "/api/events/search"), ("post", "/api/events"),
    ("put", "/api/events/{event_id}"), ("delete", "/api/events/{event_id}"),
    ("post", "/api/events/{event_id}/add-seats"), ("post", "/api/events/{event_id}/book"),
    ("get", "/api/bookings/me"), ("post", "/api/bookings/{booking_id}/cancel"),
]
ADMIN_ONLY = [PROTECTED[2], PROTECTED[3], PROTECTED[4], PROTECTED[5]]
BODY = {
    "/api/events": {"event_code": "E-1", "name": "Show", "venue": "Hall", "category": "concert",
                    "starts_at": "2099-01-01T10:00:00Z", "ticket_price": 1, "seats_available": 1},
    "/api/events/{event_id}/add-seats": {"seats": 1},
}


def call(client, method, path, headers=None):
    url = path.replace("{event_id}", "1").replace("{booking_id}", "1")
    kwargs = {"json": BODY.get(path, {})} if method in ("post", "put") else {}
    return client.request(method.upper(), url, headers=headers or {}, **kwargs)


def bearer(claims, key=SECRET_KEY):
    return {"Authorization": f"Bearer {jwt.encode(claims, key, algorithm=ALGORITHM)}"}


def later(minutes=5):
    return datetime.now(timezone.utc) + timedelta(minutes=minutes)


@pytest.mark.parametrize("method,path", PROTECTED)
def test_missing_token_is_401(client, method, path):
    response = call(client, method, path)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize("headers", [
    {"Authorization": "Bearer not-a-jwt"},
    {"Authorization": "Basic abc"},
    bearer({"sub": "1", "exp": later(-5)}),
    bearer({"sub": "1", "exp": later()}, key="wrong-key"),
    bearer({"sub": "1"}),
    bearer({"sub": "abc", "exp": later()}),
    bearer({"exp": later()}),
], ids=["garbage", "basic", "expired", "bad-signature", "no-exp", "non-numeric-sub", "no-sub"])
def test_bad_token_is_401(client, headers):
    create_admin(client)
    assert client.get("/api/events", headers=headers).status_code == 401


def test_valid_user_token_is_200(client):
    assert client.get("/api/events", headers=register_and_login(client)).status_code == 200


@pytest.mark.parametrize("method,path", ADMIN_ONLY)
def test_customer_on_admin_route_is_403(client, method, path):
    assert call(client, method, path, register_and_login(client)).status_code == 403


def test_admin_token_is_accepted(client):
    assert call(client, "post", "/api/events", create_admin(client)).status_code == 201


def test_login_returns_bearer_token(client):
    register_and_login(client)
    body = client.post("/api/auth/login", json={"email": "customer@example.com", "password": "Password123"}).json()
    assert body["access_token"] and body["token_type"] == "Bearer"


def test_openapi_has_only_a_jwt_bearer_scheme():
    schemes = app.openapi()["components"]["securitySchemes"]
    assert list(schemes) == ["bearerAuth"]
    assert {k: schemes["bearerAuth"][k] for k in ("type", "scheme", "bearerFormat")} == {
        "type": "http", "scheme": "bearer", "bearerFormat": "JWT"}


@pytest.mark.parametrize("method,path", PROTECTED)
def test_openapi_protected_routes(method, path):
    operation = app.openapi()["paths"][path][method]
    assert operation["security"] == [{"bearerAuth": []}]
    assert "401" in operation["responses"]
    if (method, path) in ADMIN_ONLY or path.endswith("/cancel"):
        assert "403" in operation["responses"]


def test_openapi_auth_routes_are_public_and_show_token_example():
    paths = app.openapi()["paths"]
    for path in ("/api/auth/register", "/api/auth/login"):
        assert "security" not in paths[path]["post"]
    assert "access_token" in app.openapi()["components"]["schemas"]["Token"]["example"]


def test_swagger_ui_persists_authorization(client):
    assert '"persistAuthorization": true' in client.get("/docs").text
