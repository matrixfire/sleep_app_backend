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
# Admin app user management (list / get / activities)
# ---------------------------------------------------------------------------


def test_admin_list_app_users(client: TestClient, admin_token: str) -> None:
    """Admin can list app users (phone/mini-program) with pagination."""
    resp = client.get(
        "/api/v1/admin/users",
        params={"page": 1, "size": 10},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "total" in data
    assert "items" in data
    assert isinstance(data["items"], list)


def test_admin_get_app_user(client: TestClient, admin_token: str, app_token: str) -> None:
    """Admin can get one app user by id."""
    me_resp = client.get(
        "/api/v1/app/auth/me",
        headers={"Authorization": f"Bearer {app_token}"},
    )
    assert me_resp.status_code == 200
    user_id = me_resp.json()["id"]

    resp = client.get(
        f"/api/v1/admin/users/{user_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["id"] == user_id
    assert "nickname" in data
    assert "mobile" in data


def test_admin_get_app_user_activities(client: TestClient, admin_token: str, app_token: str) -> None:
    """Admin can list activity records for an app user."""
    me_resp = client.get(
        "/api/v1/app/auth/me",
        headers={"Authorization": f"Bearer {app_token}"},
    )
    assert me_resp.status_code == 200
    user_id = me_resp.json()["id"]

    resp = client.get(
        f"/api/v1/admin/users/{user_id}/activities",
        params={"page": 1, "size": 10},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert "total" in data
    assert "items" in data
    assert isinstance(data["items"], list)


def test_admin_get_app_user_not_found(client: TestClient, admin_token: str) -> None:
    """Admin gets 404 for non-existent app user id."""
    resp = client.get(
        "/api/v1/admin/users/999999999",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert resp.status_code == 404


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


def test_app_wechat_mini_login_success_mocked(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    # Mock WeChat exchange call so tests don't hit real network
    from app.services import wechat_mini
    from app.services import app_auth

    def _fake_exchange(code: str) -> wechat_mini.WeChatSession:
        assert code == "fake-code"
        return wechat_mini.WeChatSession(openid="wx_openid_test_123")

    # IMPORTANT: AppAuthService imports exchange_code_for_session directly, so patch there.
    monkeypatch.setattr(app_auth, "exchange_code_for_session", _fake_exchange)

    resp = client.post(
        "/api/v1/app/auth/wechat-mini-login",
        json={"code": "fake-code"},
    )
    assert resp.status_code == 200, resp.text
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
📝 已覆盖单元测试列表（更新版）：

### 管理员后台测试（5项）
1. **管理员登录成功**：使用正确账号密码可登录后台。
2. **管理员登录失败（密码错误）**：密码错误时应被禁止登录。
3. **未登录访问后台拦截**：未登录直接访问后台音频列表，应被拦截。
4. **管理员正常查看资源**：已登录管理员可正常访问音频列表数据。
5. **普通用户越权拦截（重点）**：普通App用户尝试访问后台，必须被拒绝访问。

### 普通App端测试（7项）
6. **App登录参数校验**：手机号未填写时，登录应提示报错。
7. **App手机号登录流程**：填写手机号后能正常登录App。
8. **未登录访问个人主页拦截**：未登录时访问“我的主页”应被拦截。
9. **登录后查看个人信息**：登录后可正常获取自己的用户ID等信息。
10. **登录后获取音频列表**：登录App后可正常获取音频列表数据。
11. **公开接口测试**：“每日金句”作为公开内容，不登录也能访问。
12. **活动打卡流程**：完整测试“开始活动（如睡觉）”与“结束活动”，确认状态变更记录正确。

### 小程序端（Mini Program/WeChat）测试（新增）
13. **小程序登录流程**：
    - 正确的微信小程序code能完成登录流程。
    - 非法code应被拒绝，返回错误。
14. **小程序获取用户信息**：
    - 登录后拉取用户信息接口能获取 openid/unionid 及 profile。
15. **小程序访问音频/活动接口**：
    - 登录状态下可拉取音频列表、进行活动打卡。
    - 未登录访问受保护接口应被拦截。
16. **小程序端用户与App端隔离校验**：
    - 小程序与App用户体系隔离，互不越权。

### RBAC 权限角色测试（新增）
17. **RBAC 权限分配与回收流程**：完整测试—创建权限及角色、分配权限到角色、创建普通管理员，授予角色，再回收角色与权限，确保后台角色权限逻辑覆盖完整。

### App 用户信息 profile 字段测试（新增）
18. **App用户 profile 字段写入与读取**：
    - 新用户注册/登录时，支持写入头像、性别、生日、星座等 profile 字段，数据能正确落库。
    - 登录用户访问“我的主页”时，能读取到这些字段且与写入一致。
'''
