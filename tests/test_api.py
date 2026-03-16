from __future__ import annotations

from typing import Generator

import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture(scope="session")
def client() -> Generator[TestClient, None, None]:
    """
    Shared FastAPI test client.

    NOTE:
    - These tests assume a real database is configured in .env
      and that you've already run:
        - `python -m app.scripts.init_db`
        - `alembic upgrade head`
    - The default admin user `admin/admin123` must exist.
    """
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def admin_token(client: TestClient) -> str:
    """Obtain a JWT for the seeded admin user."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "admin123"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "access_token" in data
    return data["access_token"]


@pytest.fixture(scope="session")
def app_token(client: TestClient) -> str:
    """
    Obtain a JWT for an app user.

    This will create the user on first login if they don't exist.
    """
    resp = client.post(
        "/api/v1/app/auth/login",
        json={"phone": "13800138000"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "access_token" in data
    return data["access_token"]


# ---------------------------------------------------------------------------
# Admin auth & RBAC tests
# ---------------------------------------------------------------------------


def test_admin_login_success(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "admin123"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert body.get("token_type") == "bearer"


def test_admin_login_wrong_password(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "wrong-password"},
    )
    assert resp.status_code == 401


def test_admin_list_audios_requires_token(client: TestClient) -> None:
    resp = client.get("/api/v1/admin/audios")
    # No Authorization header at all should trigger 401 from OAuth2PasswordBearer
    assert resp.status_code in (401, 403)


def test_admin_list_audios_with_admin_token(
    client: TestClient, admin_token: str
) -> None:
    resp = client.get(
        "/api/v1/admin/audios",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    # May be 200 with empty list, or 200 with data
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data


def test_admin_endpoint_rejects_app_token(
    client: TestClient, app_token: str
) -> None:
    """
    Security regression test:
    - An app user's JWT (user_type=app) must NOT be accepted on admin endpoints.
    - Our fix in get_current_user should return 401 for such tokens.
    """
    resp = client.get(
        "/api/v1/admin/audios",
        headers={"Authorization": f"Bearer {app_token}"},
    )
    assert resp.status_code == 401


# ---------------------------------------------------------------------------
# App auth & app-facing API tests
# ---------------------------------------------------------------------------


def test_app_login_requires_identifier(client: TestClient) -> None:
    resp = client.post("/api/v1/app/auth/login", json={})
    assert resp.status_code == 400


def test_app_login_success_phone(client: TestClient, app_token: str) -> None:
    # app_token fixture already verifies success; here we just sanity-check the call again
    resp = client.post(
        "/api/v1/app/auth/login",
        json={"phone": "13800138000"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body


def test_app_me_requires_token(client: TestClient) -> None:
    resp = client.get("/api/v1/app/auth/me")
    assert resp.status_code in (401, 403)


def test_app_me_with_token(client: TestClient, app_token: str) -> None:
    resp = client.get(
        "/api/v1/app/auth/me",
        headers={"Authorization": f"Bearer {app_token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "id" in body


def test_app_audios_with_token(client: TestClient, app_token: str) -> None:
    resp = client.get(
        "/api/v1/app/audios",
        headers={"Authorization": f"Bearer {app_token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "items" in body


def test_app_daily_quote_public(client: TestClient) -> None:
    """
    Daily quote endpoint is public (no auth).
    Depending on data it may return 200 with a quote
    or 404 if today's quote is not configured.
    Both are acceptable; we just assert no 5xx.
    """
    resp = client.get("/api/v1/app/home/daily-quote")
    assert resp.status_code in (200, 404)


def test_app_activity_flow_start_end(client: TestClient, app_token: str) -> None:
    """
    Basic happy-path test for activities:
    - start an activity
    - end the current in-progress activity
    """
    headers = {"Authorization": f"Bearer {app_token}"}

    # Start
    start_resp = client.post(
        "/api/v1/app/activities/start",
        json={"activity_type": "sleep"},
        headers=headers,
    )
    assert start_resp.status_code == 200
    start_body = start_resp.json()
    assert start_body["status"] == 0  # in progress

    # End
    end_resp = client.post(
        "/api/v1/app/activities/end",
        json={"status": 1},
        headers=headers,
    )
    assert end_resp.status_code == 200
    end_body = end_resp.json()
    assert end_body["status"] == 1  # completed

