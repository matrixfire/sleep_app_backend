from __future__ import annotations

import uuid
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
# Admin RBAC grant / revoke tests
# ---------------------------------------------------------------------------


def test_rbac_admin_can_assign_and_revoke_role_and_permission(
    client: TestClient, admin_token: str
) -> None:
    """
    End-to-end RBAC test:
    - create a permission and a role
    - assign permission to role
    - create a regular admin user
    - assign role to that user
    - revoke role from user
    - revoke permission from role
    """
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Unique suffix so this test never clashes with leftover data from previous runs
    suffix = uuid.uuid4().hex[:8]

    # Create permission
    perm_code = f"reports:view:testcase:{suffix}"
    perm_resp = client.post(
        "/api/v1/admin/rbac/permissions",
        json={"perm_name": "View reports", "perm_code": perm_code},
        headers=headers,
    )
    assert perm_resp.status_code in (200, 201), perm_resp.text
    perm_body = perm_resp.json()
    assert perm_body["perm_code"] == perm_code

    # Create role
    role_code = f"report_admin_testcase_{suffix}"
    role_resp = client.post(
        "/api/v1/admin/rbac/roles",
        json={"role_name": "Report Admin", "role_code": role_code},
        headers=headers,
    )
    assert role_resp.status_code in (200, 201), role_resp.text
    role_body = role_resp.json()
    assert role_body["role_code"] == role_code

    # Assign permission to role
    assign_perm_resp = client.post(
        f"/api/v1/admin/rbac/roles/{role_code}/permissions/{perm_code}",
        headers=headers,
    )
    assert assign_perm_resp.status_code == 200, assign_perm_resp.text

    # Create a new regular admin user
    username = f"reporter1_testcase_{suffix}"
    user_resp = client.post(
        "/api/v1/admin/rbac/users",
        json={"username": username, "password": "reporter123", "status": 1},
        headers=headers,
    )
    assert user_resp.status_code in (200, 201), user_resp.text
    user_body = user_resp.json()
    user_id = user_body["id"]

    # Assign role to user
    assign_role_resp = client.post(
        f"/api/v1/admin/rbac/users/{user_id}/roles/{role_code}",
        headers=headers,
    )
    assert assign_role_resp.status_code == 200, assign_role_resp.text
    msg1 = assign_role_resp.json()["message"]
    assert "assigned" in msg1.lower()

    # Revoke role from user
    revoke_role_resp = client.delete(
        f"/api/v1/admin/rbac/users/{user_id}/roles/{role_code}",
        headers=headers,
    )
    assert revoke_role_resp.status_code == 200, revoke_role_resp.text
    msg2 = revoke_role_resp.json()["message"]
    assert "revoked" in msg2.lower()

    # Revoke permission from role
    revoke_perm_resp = client.delete(
        f"/api/v1/admin/rbac/roles/{role_code}/permissions/{perm_code}",
        headers=headers,
    )
    assert revoke_perm_resp.status_code == 200, revoke_perm_resp.text
    msg3 = revoke_perm_resp.json()["message"]
    assert "revoked" in msg3.lower()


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
    # New profile fields should be present (may be null)
    assert "nickname" in body
    assert "avatar_url" in body
    assert "gender" in body
    assert "birthday" in body
    assert "constellation" in body


def test_app_update_profile(client: TestClient, app_token: str) -> None:
    headers = {"Authorization": f"Bearer {app_token}"}

    payload = {
        "nickname": "小眠",
        "avatar_url": "https://example.com/avatar.png",
        "gender": "male",
        "birthday": "1990-01-02",
        "constellation": "摩羯座",
    }

    resp = client.patch(
        "/api/v1/app/auth/me",
        json=payload,
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    for key, value in payload.items():
        assert body[key] == value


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



'''
目前测试了以下这些事情：

### 管理员后台测试（5个）

1. **测试登录成功**：用对的账号密码，必须能成功登录后台。
2. **测试密码错误**：输错密码，必须被系统拦截。
3. **测试不登录的拦截**：不登录直接去访问后台的“音频列表”，必须被拦截。
4. **测试正常访问**：用管理员身份去访问“音频列表”，能正常看到数据。
5. **测试防越权（重点）**：拿**普通用户**的身份试图强闯管理员后台，必须被系统踢出去。

### 普通App测试（7个）

6. **测试假登录拦截**：App登录时如果不填手机号，必须报错。
7. **测试手机号登录**：填了手机号，必须能顺利登录进App。
8. **测试不登录查个人信息**：没登录时想看“我的主页”，必须被拦截。
9. **测试正常查个人信息**：登录后，能正常看到自己的用户ID。
10. **测试正常查音频**：登录后，能正常刷出App里的音频列表。
11. **测试公开内容**：“每日金句”是公开的，测试它是不是不登录也能正常访问。
12. **测试打卡流程**：完整测试一次“开始某项活动（比如睡觉）”和“结束活动”的功能，看看状态是不是记录对了。

### 新增单元测试：RBAC 权限角色测试

13. **RBAC 权限管理流程**：完整测试一次 RBAC 权限分配和回收（创建权限、角色，分配权限到角色，创建普通管理员，赋角色给用户，再回收角色和权限），确保管理员的角色和权限逻辑正确实现。

### 新增单元测试：app用户 profile 字段
14. **测试 app 用户信息 profile 字段写入与读取**：
    - 注册登录新用户时，携带头像、性别、生日、星座等新加 profile 字段，能正确写入数据库
    - 登录后访问“我的主页”，上述字段能正常返回，且与写入一致
'''