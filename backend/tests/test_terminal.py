"""
终端用户模块（module_terminal）接口测试。

前置条件（与正常启动后端相同）：
  - 已配置 env/.env.dev（或当前 ENVIRONMENT 对应文件），数据库可连
  - MySQL / PostgreSQL、Redis 服务已启动（应用 lifespan 会初始化 Redis、任务调度等）
  - 已执行 Alembic 迁移，存在 terminal_user 表

运行方式（在 backend 目录下）：
  uv run pytest tests/test_terminal.py -v
  或：python -m pytest tests/test_terminal.py -v

说明：
  - conftest 会设置 FASTAPIADMIN_PYTEST=1，关闭路由级 RateLimiter，避免连跑多条用例时 429。
  - 微信登录依赖 WECHAT_MINI_MOCK_ENABLE=true（开发环境默认），无需真实 AppId。
"""

from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient


TERMINAL_LOGIN = "/terminal/auth/wechat/login"
TERMINAL_REFRESH = "/terminal/auth/token/refresh"
TERMINAL_LOGOUT = "/terminal/auth/logout"
TERMINAL_PHONE_BIND = "/terminal/auth/phone/bind"
TERMINAL_PROFILE_ME = "/terminal/profile/me"
TERMINAL_ADMIN_USER_LIST = "/terminal/admin/user/list"
TERMINAL_ADMIN_USER_DETAIL = "/terminal/admin/user/detail"
TERMINAL_ADMIN_USER_UPDATE = "/terminal/admin/user/update"
TERMINAL_ADMIN_USER_DELETE = "/terminal/admin/user/delete"
TERMINAL_ADMIN_USER_AVAILABLE = "/terminal/admin/user/available/setting"
TERMINAL_ADMIN_USER_FAVORITE_LOGS = "/terminal/admin/user/{id}/favorite/logs"
TERMINAL_ADMIN_USER_PLAY_LOGS = "/terminal/admin/user/{id}/play/logs"
TERMINAL_ADMIN_USER_BROWSE_LOGS = "/terminal/admin/user/{id}/browse/logs"
TERMINAL_ADMIN_USER_SHARE_LOGS = "/terminal/admin/user/{id}/share/logs"
TERMINAL_ADMIN_USER_LOGIN_LOGS = "/terminal/admin/user/{id}/login/logs"
ADMIN_LOGIN = "/system/auth/login"


def _auth_headers(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def _assert_success_envelope(body: dict) -> None:
    assert body.get("success") is True
    assert "data" in body


def _login(test_client: TestClient, code: str) -> dict[str, str]:
    r = test_client.post(TERMINAL_LOGIN, json={"code": code})
    assert r.status_code == 200, r.text
    payload = r.json()
    _assert_success_envelope(payload)
    data = payload["data"]
    assert "access_token" in data and "refresh_token" in data
    return {"access_token": data["access_token"], "refresh_token": data["refresh_token"]}


def _admin_login(test_client: TestClient) -> str:
    r = test_client.post(ADMIN_LOGIN, data={"username": "admin", "password": "123456"})
    assert r.status_code == 200, r.text
    body = r.json()
    _assert_success_envelope(body)
    token = body["data"]["access_token"]
    assert token
    return token


def _get_terminal_user_id(test_client: TestClient) -> int:
    tokens = _login(test_client, f"pytest-admin-query-{uuid.uuid4()}")
    r = test_client.get(TERMINAL_PROFILE_ME, headers=_auth_headers(tokens["access_token"]))
    assert r.status_code == 200, r.text
    body = r.json()
    _assert_success_envelope(body)
    return int(body["data"]["id"])


def test_terminal_wechat_login_success(test_client: TestClient) -> None:
    """微信登录（MOCK）：返回 access_token、refresh_token、expires_in、token_type。"""
    r = test_client.post(TERMINAL_LOGIN, json={"code": f"pytest-login-{uuid.uuid4()}"})
    assert r.status_code == 200, r.text
    body = r.json()
    _assert_success_envelope(body)
    data = body["data"]
    for key in ("access_token", "refresh_token", "expires_in", "token_type"):
        assert key in data
    assert data["token_type"]
    assert int(data["expires_in"]) > 0


def test_terminal_wechat_login_validation_empty_code(test_client: TestClient) -> None:
    """缺少有效 code 应 422。"""
    r = test_client.post(TERMINAL_LOGIN, json={"code": ""})
    assert r.status_code == 422


def test_terminal_profile_me_unauthorized(test_client: TestClient) -> None:
    """未带 Token 访问资料接口应失败。"""
    r = test_client.get(TERMINAL_PROFILE_ME)
    assert r.status_code == 401


def test_terminal_full_flow_login_profile_refresh_logout(test_client: TestClient) -> None:
    """串联：登录 → GET/PATCH 资料 → 刷新 token → 登出 → 再访问 /me 应 401。"""
    tokens = _login(test_client, f"pytest-flow-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    r_get = test_client.get(TERMINAL_PROFILE_ME, headers=headers)
    assert r_get.status_code == 200, r_get.text
    body_get = r_get.json()
    _assert_success_envelope(body_get)
    profile = body_get["data"]
    assert "id" in profile and "openid" in profile
    assert profile["openid"].startswith("mock_")

    nickname = f"pytest-nick-{uuid.uuid4().hex[:8]}"
    r_patch = test_client.patch(
        TERMINAL_PROFILE_ME,
        headers=headers,
        json={"nickname": nickname, "gender": "1"},
    )
    assert r_patch.status_code == 200, r_patch.text
    body_patch = r_patch.json()
    _assert_success_envelope(body_patch)
    assert body_patch["data"]["nickname"] == nickname
    assert body_patch["data"]["gender"] == "1"

    r_refresh = test_client.post(
        TERMINAL_REFRESH, json={"refresh_token": tokens["refresh_token"]}
    )
    assert r_refresh.status_code == 200, r_refresh.text
    refreshed = r_refresh.json()
    _assert_success_envelope(refreshed)
    new_access = refreshed["data"]["access_token"]
    new_headers = _auth_headers(new_access)

    r_get2 = test_client.get(TERMINAL_PROFILE_ME, headers=new_headers)
    assert r_get2.status_code == 200, r_get2.text

    r_out = test_client.post(TERMINAL_LOGOUT, json={"token": new_access})
    assert r_out.status_code == 200, r_out.text
    assert r_out.json().get("success") is True

    r_me_after = test_client.get(TERMINAL_PROFILE_ME, headers=new_headers)
    assert r_me_after.status_code == 401


def test_terminal_admin_user_list_unauthorized(test_client: TestClient) -> None:
    """运营端终端用户列表：未带后台 Token 应 401。"""
    r = test_client.get(TERMINAL_ADMIN_USER_LIST)
    assert r.status_code == 401


def test_terminal_admin_user_detail_unauthorized(test_client: TestClient) -> None:
    r = test_client.get(f"{TERMINAL_ADMIN_USER_DETAIL}/1")
    assert r.status_code == 401


def test_terminal_admin_user_update_unauthorized(test_client: TestClient) -> None:
    r = test_client.put(f"{TERMINAL_ADMIN_USER_UPDATE}/1", json={"nickname": "x"})
    assert r.status_code == 401


def test_terminal_admin_user_delete_unauthorized(test_client: TestClient) -> None:
    r = test_client.request("DELETE", TERMINAL_ADMIN_USER_DELETE, json=[1])
    assert r.status_code == 401


def test_terminal_admin_user_available_unauthorized(test_client: TestClient) -> None:
    r = test_client.patch(TERMINAL_ADMIN_USER_AVAILABLE, json={"ids": [1], "status": "1"})
    assert r.status_code == 401


@pytest.mark.parametrize(
    "url_template",
    [
        TERMINAL_ADMIN_USER_FAVORITE_LOGS,
        TERMINAL_ADMIN_USER_PLAY_LOGS,
        TERMINAL_ADMIN_USER_BROWSE_LOGS,
        TERMINAL_ADMIN_USER_SHARE_LOGS,
        TERMINAL_ADMIN_USER_LOGIN_LOGS,
    ],
)
def test_terminal_admin_user_log_apis_unauthorized(
    test_client: TestClient, url_template: str
) -> None:
    r = test_client.get(url_template.format(id=1))
    assert r.status_code == 401


def test_terminal_admin_user_log_apis_query_success(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    terminal_user_id = _get_terminal_user_id(test_client)
    headers = _auth_headers(admin_token)
    urls = [
        TERMINAL_ADMIN_USER_FAVORITE_LOGS,
        TERMINAL_ADMIN_USER_PLAY_LOGS,
        TERMINAL_ADMIN_USER_BROWSE_LOGS,
        TERMINAL_ADMIN_USER_SHARE_LOGS,
        TERMINAL_ADMIN_USER_LOGIN_LOGS,
    ]

    for url in urls:
        r = test_client.get(
            url.format(id=terminal_user_id),
            headers=headers,
            params={"page_no": 1, "page_size": 10},
        )
        assert r.status_code == 200, r.text
        body = r.json()
        _assert_success_envelope(body)
        data = body["data"]
        assert set(("items", "total", "page_no", "page_size", "has_next")).issubset(data.keys())
        assert isinstance(data["items"], list)
        assert data["page_no"] == 1
        assert data["page_size"] == 10


def test_terminal_phone_bind_not_implemented(test_client: TestClient) -> None:
    """绑定手机号为预留接口：返回业务错误文案。"""
    tokens = _login(test_client, f"pytest-phone-{uuid.uuid4()}")
    r = test_client.post(TERMINAL_PHONE_BIND, headers=_auth_headers(tokens["access_token"]))
    assert r.status_code >= 400
    body = r.json()
    assert body.get("success") is False
    assert "尚未开放" in (body.get("msg") or "")
