import pytest
from fastapi.routing import APIRoute

from app.api.v1.endpoints.admin import router as admin_router
from tests.conftest import ADMIN

LOGIN = "/api/v1/auth/login"
REFRESH = "/api/v1/auth/refresh"
DASHBOARD = "/api/v1/admin/dashboard"


def test_login_sets_httponly_strict_cookie(client):
    response = client.post(LOGIN, json=ADMIN)
    assert response.status_code == 200
    assert "password_hash" not in response.text
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie


@pytest.mark.parametrize(
    "body",
    [{**ADMIN, "password": "wrong"}, {**ADMIN, "email": "nobody@example.com"}],
)
def test_bad_login_gives_same_answer(client, body):
    response = client.post(LOGIN, json=body)
    assert response.status_code == 401
    assert response.json() == {"detail": "Email or password is incorrect."}


def test_login_is_rate_limited(client):
    codes = [client.post(LOGIN, json={**ADMIN, "password": "x"}).status_code for _ in range(11)]
    assert codes == [401] * 10 + [429]


def test_every_admin_route_needs_login(client):
    routes = [r for r in admin_router.routes if isinstance(r, APIRoute)]
    assert len(routes) >= 12
    for route in routes:
        path = "/api/v1" + route.path.replace("{article_id}", "x").replace("{subscriber_id}", "x")
        for method in route.methods:
            assert client.request(method, path).status_code == 401, (method, path)


def test_refresh_token_is_not_an_access_token(client):
    client.post(LOGIN, json=ADMIN)
    refresh = client.cookies["refresh_token"]
    response = client.get(DASHBOARD, headers={"Authorization": f"Bearer {refresh}"})
    assert response.status_code == 401


def test_refresh_then_logout_revokes_tokens(admin):
    refresh = admin.cookies["refresh_token"]
    assert admin.post(REFRESH).status_code == 200
    assert admin.post("/api/v1/auth/logout").status_code == 204
    assert admin.get(DASHBOARD).status_code == 401
    admin.cookies.set("refresh_token", refresh)
    assert admin.post(REFRESH).status_code == 401
