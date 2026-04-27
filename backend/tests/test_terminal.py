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

from datetime import date, datetime
from pathlib import Path
from types import SimpleNamespace
import uuid

import pytest
from fastapi.testclient import TestClient

from app.api.v1.module_ym_app_admin.user_manage.terminal.log_event_service import (
    BEHAVIOR_LOGIN,
    TerminalBehaviorLogEventService,
)
from app.api.v1.module_ym_app_admin.recommendation_manage.services.client_service import (
    RecommendationClientService,
)
from app.api.v1.module_ym_app_admin.platform_settings.daily_recommend.service import (
    DailyRecommendService,
)
from app.core.exceptions import CustomException


TERMINAL_LOGIN = "/terminal/auth/wechat/login"
TERMINAL_PHONE_CODE_SEND = "/terminal/auth/phone/code/send"
TERMINAL_PHONE_LOGIN = "/terminal/auth/phone/login"
TERMINAL_REFRESH = "/terminal/auth/token/refresh"
TERMINAL_LOGOUT = "/terminal/auth/logout"
TERMINAL_CANCEL = "/terminal/auth/cancel"
TERMINAL_PHONE_BIND = "/terminal/auth/phone/bind"
TERMINAL_PROFILE_ME = "/terminal/profile/me"
TERMINAL_PROFILE_DASHBOARD = "/terminal/profile/dashboard"
TERMINAL_PROFILE_PREFERENCE = "/terminal/profile/preference"
TERMINAL_PROFILE_PREFERENCE_SLEEP = "/terminal/profile/preference/sleep"
TERMINAL_PROFILE_PREFERENCE_NAP = "/terminal/profile/preference/nap"
TERMINAL_PROFILE_PREFERENCE_FOCUS = "/terminal/profile/preference/focus"
TERMINAL_PROFILE_PREFERENCE_BREATH = "/terminal/profile/preference/breath"
TERMINAL_PROFILE_PREFERENCE_MEDITATION = "/terminal/profile/preference/meditation"
TERMINAL_SLEEP_RECORD = "/terminal/sleep/record"
TERMINAL_SLEEP_RECORD_LATEST = "/terminal/sleep/record/latest"
TERMINAL_NAP_RECORD = "/terminal/nap/record"
TERMINAL_NAP_RECORD_LATEST = "/terminal/nap/record/latest"
TERMINAL_FOCUS_RECORD = "/terminal/focus/record"
TERMINAL_FOCUS_RECORD_LATEST = "/terminal/focus/record/latest"
TERMINAL_BREATH_RECORD = "/terminal/breath/record"
TERMINAL_BREATH_RECORD_LATEST = "/terminal/breath/record/latest"
TERMINAL_MEDITATION_RECORD = "/terminal/meditation/record"
TERMINAL_MEDITATION_RECORD_LATEST = "/terminal/meditation/record/latest"
TERMINAL_FILE_UPLOAD = "/terminal/file/upload"
TERMINAL_MIX = "/terminal/mix"
TERMINAL_MIX_LIST = "/terminal/mix/list"
TERMINAL_ADMIN_USER_MIX_LIST = "/terminal/admin/user/{id}/mix/list"
TERMINAL_ADMIN_USER_LIST = "/terminal/admin/user/list"
TERMINAL_ADMIN_USER_DETAIL = "/terminal/admin/user/detail"
TERMINAL_ADMIN_USER_DASHBOARD = "/terminal/admin/user/{id}/dashboard"
TERMINAL_ADMIN_USER_BAN = "/terminal/admin/user/{id}/ban"
TERMINAL_ADMIN_USER_UNBAN = "/terminal/admin/user/{id}/unban"
TERMINAL_ADMIN_USER_UPDATE = "/terminal/admin/user/update"
TERMINAL_ADMIN_USER_DELETE = "/terminal/admin/user/delete"
TERMINAL_ADMIN_USER_AVAILABLE = "/terminal/admin/user/available/setting"
TERMINAL_ADMIN_USER_LOGIN_LOGS = "/terminal/admin/user/{id}/login/logs"
TERMINAL_ADMIN_USER_FAVORITE_LOGS = "/terminal/admin/user/{id}/favorite/logs"
TERMINAL_ADMIN_USER_PLAY_LOGS = "/terminal/admin/user/{id}/play/logs"
TERMINAL_ADMIN_USER_BROWSE_LOGS = "/terminal/admin/user/{id}/browse/logs"
TERMINAL_ADMIN_USER_SHARE_LOGS = "/terminal/admin/user/{id}/share/logs"
TERMINAL_ADMIN_MESSAGE = "/terminal/admin/message"
TERMINAL_ADMIN_MESSAGE_LIST = "/terminal/admin/message/list"
TERMINAL_CLIENT_MESSAGE_LIST = "/terminal/message/list"
TERMINAL_CLIENT_MESSAGE_READ = "/terminal/message/{id}/read"
TERMINAL_CLIENT_MESSAGE_UNREAD_COUNT = "/terminal/message/unread/count"
TERMINAL_FEEDBACK = "/terminal/feedback"
TERMINAL_FEEDBACK_LIST = "/terminal/feedback/list"
TERMINAL_ADMIN_FEEDBACK_LIST = "/terminal/admin/feedback/list"
TERMINAL_ADMIN_FEEDBACK_READ = "/terminal/admin/feedback/{id}/read"
TERMINAL_ADMIN_FEEDBACK_REPLY = "/terminal/admin/feedback/{id}/reply"
TERMINAL_ADMIN_FEEDBACK_RESOLVE = "/terminal/admin/feedback/{id}/resolve"
TERMINAL_DEVICE_BIND = "/terminal/device/bind"
TERMINAL_DEVICE_UNBIND = "/terminal/device/unbind"
TERMINAL_DEVICE_LIST = "/terminal/device/list"
TERMINAL_ADMIN_DEVICE_LIST = "/terminal/admin/device/list"
TERMINAL_BEHAVIOR_FAVORITE = "/terminal/behavior/favorite"
TERMINAL_FAVORITE = "/terminal/favorite"
TERMINAL_FAVORITE_LIST = "/terminal/favorite/list"
TERMINAL_BEHAVIOR_PLAY = "/terminal/behavior/play"
TERMINAL_BEHAVIOR_BROWSE = "/terminal/behavior/browse"
TERMINAL_BEHAVIOR_SHARE = "/terminal/behavior/share"
TERMINAL_BEHAVIOR_FAVORITE_LIST = "/terminal/behavior/favorite/list"
TERMINAL_BEHAVIOR_HISTORY_PLAY = "/terminal/behavior/history/play"
TERMINAL_BEHAVIOR_HISTORY_BROWSE = "/terminal/behavior/history/browse"
TERMINAL_HISTORY_LIST = "/terminal/history/list"
TERMINAL_HISTORY_DELETE = "/terminal/history"
TERMINAL_DAILY_RECOMMEND_TODAY = "/terminal/daily-recommend/today"
TERMINAL_RECOMMENDATION_TODAY = "/terminal/recommendation/today"
TERMINAL_ADMIN_RECOMMENDATION = "/terminal/admin/recommendation"
TERMINAL_ADMIN_RECOMMENDATION_LIST = "/terminal/admin/recommendation/list"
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


def _make_phone() -> str:
    return f"1{str(uuid.uuid4().int % 10_000_000_000).zfill(10)}"


def _admin_login(test_client: TestClient) -> str:
    r = test_client.post(ADMIN_LOGIN, data={"username": "admin", "password": "123456"})
    assert r.status_code == 200, r.text
    body = r.json()
    _assert_success_envelope(body)
    token = body["data"]["access_token"]
    assert token
    return token


def _login_and_get_terminal_user_id(test_client: TestClient) -> tuple[str, int]:
    tokens = _login(test_client, f"pytest-behavior-{uuid.uuid4()}")
    access = tokens["access_token"]
    profile = test_client.get(TERMINAL_PROFILE_ME, headers=_auth_headers(access))
    assert profile.status_code == 200, profile.text
    body = profile.json()
    _assert_success_envelope(body)
    return access, body["data"]["id"]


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


def test_terminal_profile_dashboard_unauthorized(test_client: TestClient) -> None:
    r = test_client.get(TERMINAL_PROFILE_DASHBOARD)
    assert r.status_code == 401


def test_terminal_mix_list_unauthorized(test_client: TestClient) -> None:
    r = test_client.get(TERMINAL_MIX_LIST)
    assert r.status_code == 401


def test_terminal_mix_crud_and_idor_guardrail(test_client: TestClient) -> None:
    user1_tokens = _login(test_client, f"pytest-mix-u1-{uuid.uuid4()}")
    user1_headers = _auth_headers(user1_tokens["access_token"])
    user2_tokens = _login(test_client, f"pytest-mix-u2-{uuid.uuid4()}")
    user2_headers = _auth_headers(user2_tokens["access_token"])

    r_create = test_client.post(
        TERMINAL_MIX,
        headers=user1_headers,
        json={
            "mix_name": "Night Focus",
            "bg_image": "https://cdn.example.com/mix-bg.png",
            "items": [
                {"sound_id": 11, "volume": 40, "pan": -20},
                {"sound_id": 22, "volume": 60, "pan": 30},
            ],
        },
    )
    assert r_create.status_code == 200, r_create.text
    create_body = r_create.json()
    _assert_success_envelope(create_body)
    mix_id = create_body["data"]["id"]
    assert len(create_body["data"]["items"]) == 2
    assert create_body["data"]["items"][0]["pan"] == -20
    assert create_body["data"]["items"][1]["pan"] == 30

    r_list = test_client.get(
        TERMINAL_MIX_LIST,
        headers=user1_headers,
        params={"page_no": 1, "page_size": 10},
    )
    assert r_list.status_code == 200, r_list.text
    list_body = r_list.json()
    _assert_success_envelope(list_body)
    assert list_body["data"]["page_no"] == 1
    assert list_body["data"]["page_size"] == 10
    assert "total" in list_body["data"]
    assert any(item["id"] == mix_id for item in list_body["data"]["items"])

    r_detail = test_client.get(f"{TERMINAL_MIX}/{mix_id}", headers=user1_headers)
    assert r_detail.status_code == 200, r_detail.text
    detail_body = r_detail.json()
    _assert_success_envelope(detail_body)
    assert detail_body["data"]["mix_name"] == "Night Focus"
    assert detail_body["data"]["is_favorite"] is False

    r_favorite_mix = test_client.post(
        TERMINAL_FAVORITE,
        headers=user1_headers,
        json={
            "resource_type": "MIX",
            "resource_id": str(mix_id),
            "resource_title": "Night Focus",
            "resource_cover_url": "https://cdn.example.com/mix-cover.png",
        },
    )
    assert r_favorite_mix.status_code == 200, r_favorite_mix.text

    r_detail_favorited = test_client.get(f"{TERMINAL_MIX}/{mix_id}", headers=user1_headers)
    assert r_detail_favorited.status_code == 200, r_detail_favorited.text
    detail_favorited_body = r_detail_favorited.json()
    _assert_success_envelope(detail_favorited_body)
    assert detail_favorited_body["data"]["is_favorite"] is True

    r_idor = test_client.get(f"{TERMINAL_MIX}/{mix_id}", headers=user2_headers)
    assert r_idor.status_code >= 400
    idor_body = r_idor.json()
    assert idor_body.get("success") is False

    r_patch = test_client.patch(
        f"{TERMINAL_MIX}/{mix_id}",
        headers=user1_headers,
        json={
            "mix_name": "Night Focus 2",
            "items": [{"sound_id": 33, "volume": 70, "pan": 100}],
        },
    )
    assert r_patch.status_code == 200, r_patch.text
    patch_body = r_patch.json()
    _assert_success_envelope(patch_body)
    assert patch_body["data"]["mix_name"] == "Night Focus 2"
    assert patch_body["data"]["items"] == [{"sound_id": 33, "volume": 70, "pan": 100}]

    r_delete = test_client.delete(f"{TERMINAL_MIX}/{mix_id}", headers=user1_headers)
    assert r_delete.status_code == 200, r_delete.text
    assert r_delete.json().get("success") is True

    r_after = test_client.get(f"{TERMINAL_MIX}/{mix_id}", headers=user1_headers)
    assert r_after.status_code >= 400
    after_body = r_after.json()
    assert after_body.get("success") is False


def test_terminal_mix_create_duplicate_sound_ids_validation(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-mix-dup-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r = test_client.post(
        TERMINAL_MIX,
        headers=headers,
        json={
            "mix_name": "dup",
            "items": [
                {"sound_id": 1, "volume": 20, "pan": 0},
                {"sound_id": 1, "volume": 80, "pan": 0},
            ],
        },
    )
    assert r.status_code == 422


def test_terminal_mix_pan_range_validation(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-mix-pan-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r = test_client.post(
        TERMINAL_MIX,
        headers=headers,
        json={
            "mix_name": "pan-range",
            "items": [{"sound_id": 1, "volume": 50, "pan": 101}],
        },
    )
    assert r.status_code == 422


def test_terminal_mix_create_limit_50_guardrail(
    test_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    tokens = _login(test_client, f"pytest-mix-limit-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    async def _fake_count(*_args, **_kwargs):
        return 50

    monkeypatch.setattr(
        "app.api.v1.module_ym_app_admin.user_manage.repositories.mix_repository."
        "UserMixCRUD.count_by_user_id_crud",
        _fake_count,
    )
    r = test_client.post(
        TERMINAL_MIX,
        headers=headers,
        json={
            "mix_name": "limit-test",
            "items": [{"sound_id": 1, "volume": 50, "pan": 0}],
        },
    )
    assert r.status_code >= 400
    body = r.json()
    assert body.get("success") is False
    assert "最多可创建 50 个混音作品" in (body.get("msg") or "")


def test_terminal_mix_update_transaction_atomicity(
    test_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    tokens = _login(test_client, f"pytest-mix-atomic-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_MIX,
        headers=headers,
        json={
            "mix_name": "atomic",
            "items": [{"sound_id": 11, "volume": 40, "pan": -10}],
        },
    )
    assert r_create.status_code == 200, r_create.text
    mix_id = r_create.json()["data"]["id"]

    async def _raise_replace_items(*_args, **_kwargs):
        raise RuntimeError("mock replace failure")

    monkeypatch.setattr(
        "app.api.v1.module_ym_app_admin.user_manage.services.mix_service."
        "TerminalMixService._replace_items",
        _raise_replace_items,
    )
    with pytest.raises(RuntimeError):
        test_client.patch(
            f"{TERMINAL_MIX}/{mix_id}",
            headers=headers,
            json={"items": [{"sound_id": 22, "volume": 80, "pan": 20}]},
        )

    r_detail = test_client.get(f"{TERMINAL_MIX}/{mix_id}", headers=headers)
    assert r_detail.status_code == 200, r_detail.text
    body = r_detail.json()
    _assert_success_envelope(body)
    assert body["data"]["items"] == [{"sound_id": 11, "volume": 40, "pan": -10}]


def test_terminal_admin_user_mix_list_by_target_user(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    user1_tokens = _login(test_client, f"pytest-admin-mix-u1-{uuid.uuid4()}")
    user1_headers = _auth_headers(user1_tokens["access_token"])
    user1_profile = test_client.get(TERMINAL_PROFILE_ME, headers=user1_headers)
    assert user1_profile.status_code == 200, user1_profile.text
    user1_id = user1_profile.json()["data"]["id"]

    r_create = test_client.post(
        TERMINAL_MIX,
        headers=user1_headers,
        json={
            "mix_name": "admin-view-mix",
            "items": [{"sound_id": 101, "volume": 55, "pan": 0}],
        },
    )
    assert r_create.status_code == 200, r_create.text

    r_admin_list = test_client.get(
        TERMINAL_ADMIN_USER_MIX_LIST.format(id=user1_id),
        headers=_auth_headers(admin_token),
    )
    assert r_admin_list.status_code == 200, r_admin_list.text
    body = r_admin_list.json()
    _assert_success_envelope(body)
    assert any(item["mix_name"] == "admin-view-mix" for item in body["data"])


def test_terminal_file_upload_unauthorized(test_client: TestClient) -> None:
    r = test_client.post(
        TERMINAL_FILE_UPLOAD,
        files={"file": ("avatar.png", b"png-bytes", "image/png")},
    )
    assert r.status_code == 401


def test_terminal_file_upload_success_uses_common_image_service(
    test_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    tokens = _login(test_client, f"pytest-upload-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    async def _fake_upload_image_service(*, base_url: str, file, upload_type: str = "local") -> dict:
        assert file.filename == "avatar.png"
        assert upload_type == "local"
        assert base_url
        return {
            "file_path": "/tmp/avatar.png",
            "file_name": "avatar.png",
            "origin_name": "avatar.png",
            "file_url": "http://testserver/tmp/avatar.png",
        }

    monkeypatch.setattr(
        "app.api.v1.module_common.file.service.FileService.upload_image_service",
        _fake_upload_image_service,
    )

    r = test_client.post(
        TERMINAL_FILE_UPLOAD,
        headers=headers,
        files={"file": ("avatar.png", b"fake-png", "image/png")},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    _assert_success_envelope(body)
    assert body["data"]["origin_name"] == "avatar.png"


def test_terminal_file_upload_reject_non_image(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-upload-non-image-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r = test_client.post(
        TERMINAL_FILE_UPLOAD,
        headers=headers,
        files={"file": ("script.py", b"print('x')", "text/plain")},
    )
    assert r.status_code >= 400
    body = r.json()
    assert body.get("success") is False
    assert "仅支持上传图片文件" in (body.get("msg") or "")


def test_terminal_profile_preference_get_patch_and_admin_reflect(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    tokens = _login(test_client, f"pytest-pref-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    r_get = test_client.get(TERMINAL_PROFILE_PREFERENCE, headers=headers)
    assert r_get.status_code == 200, r_get.text
    get_body = r_get.json()
    _assert_success_envelope(get_body)
    pref = get_body["data"]
    for key in (
        "pref_sound_id",
        "is_sleep_on",
        "is_nap_on",
        "is_focus_on",
        "is_breath_on",
        "is_meditation_on",
        "is_mix_play_on",
        "sleep_volume",
        "nap_volume",
        "sleep_alarm_url",
        "sleep_wake_url",
        "nap_alarm_url",
        "focus_music_url",
        "breath_sound_url",
    ):
        assert key in pref

    patch_payload = {
        "pref_sound_id": 123,
        "is_sleep_on": 0,
        "is_nap_on": 1,
        "is_focus_on": 1,
        "is_breath_on": 0,
        "is_meditation_on": 1,
        "is_mix_play_on": 0,
        "sleep_volume": 40,
        "sleep_alarm_url": "https://cdn.example.com/sleep-alarm.mp3",
        "sleep_wake_url": "https://cdn.example.com/sleep-wake.mp3",
        "sleep_alarm_bg": "https://cdn.example.com/sleep-alarm-bg.png",
        "is_sleep_vibrate_on": 1,
        "is_sleep_auto_play": 1,
        "nap_volume": 60,
        "nap_alarm_url": "https://cdn.example.com/nap-alarm.mp3",
        "nap_sound_url": "https://cdn.example.com/nap-sound.mp3",
        "is_nap_vibrate_on": 1,
        "is_nap_auto_play": 0,
        "focus_duration": 30,
        "focus_tag_ids": "1,2,3",
        "focus_music_url": "https://cdn.example.com/focus.mp3",
        "breath_duration": 12,
        "is_breath_sound_on": 1,
        "is_breath_vibrate_on": 1,
        "breath_sound_url": "https://cdn.example.com/breath.mp3",
    }
    r_patch = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE,
        headers=headers,
        json=patch_payload,
    )
    assert r_patch.status_code == 200, r_patch.text
    patch_body = r_patch.json()
    _assert_success_envelope(patch_body)
    for key, value in patch_payload.items():
        assert patch_body["data"][key] == value

    profile = test_client.get(TERMINAL_PROFILE_ME, headers=headers)
    assert profile.status_code == 200, profile.text
    profile_body = profile.json()
    _assert_success_envelope(profile_body)
    terminal_user_id = profile_body["data"]["id"]

    detail = test_client.get(
        f"{TERMINAL_ADMIN_USER_DETAIL}/{terminal_user_id}",
        headers=_auth_headers(admin_token),
    )
    assert detail.status_code == 200, detail.text
    detail_body = detail.json()
    _assert_success_envelope(detail_body)
    homepage = detail_body["data"]["homepage_preference"]
    assert homepage["selected_sound_id"] == 123
    assert homepage["sleep_enabled"] is False
    assert homepage["nap_enabled"] is True
    assert homepage["mix_play_enabled"] is False

    usage = detail_body["data"]["function_usage"]
    assert usage["sleep"]["alarm_url"] == "https://cdn.example.com/sleep-alarm.mp3"
    assert usage["sleep"]["wake_url"] == "https://cdn.example.com/sleep-wake.mp3"
    assert usage["sleep"]["vibration_enabled"] is True
    assert usage["nap"]["alarm_url"] == "https://cdn.example.com/nap-alarm.mp3"
    assert usage["nap"]["sound_url"] == "https://cdn.example.com/nap-sound.mp3"
    assert usage["focus"]["music_url"] == "https://cdn.example.com/focus.mp3"
    assert usage["breath"]["sound_url"] == "https://cdn.example.com/breath.mp3"
    assert usage["breath"]["vibration_enabled"] is True


def test_terminal_profile_preference_patch_boundary_validation(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-boundary-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    # 开关字段只能是 0/1
    r_flag = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE,
        headers=headers,
        json={"is_sleep_on": 2},
    )
    assert r_flag.status_code == 422

    # 音量超范围
    r_volume = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE,
        headers=headers,
        json={"sleep_volume": 101},
    )
    assert r_volume.status_code == 422

    # URL 超长（255）
    r_url = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE,
        headers=headers,
        json={"sleep_alarm_url": "x" * 300},
    )
    assert r_url.status_code == 422


def test_terminal_profile_sleep_preference_get_patch(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-sleep-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    r_get = test_client.get(TERMINAL_PROFILE_PREFERENCE_SLEEP, headers=headers)
    assert r_get.status_code == 200, r_get.text
    get_body = r_get.json()
    _assert_success_envelope(get_body)
    assert "sleep_alarm_url" in get_body["data"]
    assert "is_sleep_on" in get_body["data"]

    r_patch = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_SLEEP,
        headers=headers,
        json={
            "is_sleep_on": 0,
            "sleep_volume": 30,
            "sleep_alarm_url": "https://cdn.example.com/sleep-a.mp3",
        },
    )
    assert r_patch.status_code == 200, r_patch.text
    patch_body = r_patch.json()
    _assert_success_envelope(patch_body)
    assert patch_body["data"]["is_sleep_on"] == 0
    assert patch_body["data"]["sleep_volume"] == 30
    assert patch_body["data"]["sleep_alarm_url"] == "https://cdn.example.com/sleep-a.mp3"


def test_terminal_profile_nap_preference_get_patch(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-nap-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    r_get = test_client.get(TERMINAL_PROFILE_PREFERENCE_NAP, headers=headers)
    assert r_get.status_code == 200, r_get.text
    get_body = r_get.json()
    _assert_success_envelope(get_body)
    assert "nap_alarm_url" in get_body["data"]
    assert "is_nap_on" in get_body["data"]

    r_patch = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_NAP,
        headers=headers,
        json={
            "is_nap_on": 1,
            "nap_volume": 35,
            "nap_alarm_url": "https://cdn.example.com/nap-a.mp3",
            "nap_sound_url": "https://cdn.example.com/nap-s.mp3",
            "is_nap_vibrate_on": 1,
        },
    )
    assert r_patch.status_code == 200, r_patch.text
    patch_body = r_patch.json()
    _assert_success_envelope(patch_body)
    assert patch_body["data"]["is_nap_on"] == 1
    assert patch_body["data"]["nap_volume"] == 35
    assert patch_body["data"]["nap_alarm_url"] == "https://cdn.example.com/nap-a.mp3"


def test_terminal_profile_focus_preference_get_patch(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-focus-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    r_get = test_client.get(TERMINAL_PROFILE_PREFERENCE_FOCUS, headers=headers)
    assert r_get.status_code == 200, r_get.text
    get_body = r_get.json()
    _assert_success_envelope(get_body)
    assert "focus_duration" in get_body["data"]
    assert "is_focus_on" in get_body["data"]

    r_patch = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_FOCUS,
        headers=headers,
        json={
            "is_focus_on": 1,
            "focus_duration": 45,
            "focus_tag_ids": "10,11",
            "focus_mode": "tomato",
            "focus_music_url": "https://cdn.example.com/focus-a.mp3",
            "tomato_short_rest": 5,
            "tomato_long_rest": 15,
        },
    )
    assert r_patch.status_code == 200, r_patch.text
    patch_body = r_patch.json()
    _assert_success_envelope(patch_body)
    assert patch_body["data"]["focus_duration"] == 45
    assert patch_body["data"]["focus_mode"] == "tomato"


def test_terminal_profile_breath_preference_get_patch(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-breath-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    r_get = test_client.get(TERMINAL_PROFILE_PREFERENCE_BREATH, headers=headers)
    assert r_get.status_code == 200, r_get.text
    get_body = r_get.json()
    _assert_success_envelope(get_body)
    assert "breath_duration" in get_body["data"]
    assert "is_breath_on" in get_body["data"]

    r_patch = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_BREATH,
        headers=headers,
        json={
            "is_breath_on": 1,
            "breath_duration": 10,
            "is_breath_sound_on": 1,
            "is_breath_vibrate_on": 1,
            "breath_sound_url": "https://cdn.example.com/breath-a.mp3",
        },
    )
    assert r_patch.status_code == 200, r_patch.text
    patch_body = r_patch.json()
    _assert_success_envelope(patch_body)
    assert patch_body["data"]["breath_duration"] == 10
    assert patch_body["data"]["is_breath_vibrate_on"] == 1


def test_terminal_profile_meditation_preference_get_patch(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-meditation-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    r_get = test_client.get(TERMINAL_PROFILE_PREFERENCE_MEDITATION, headers=headers)
    assert r_get.status_code == 200, r_get.text
    get_body = r_get.json()
    _assert_success_envelope(get_body)
    assert "is_meditation_on" in get_body["data"]

    r_patch = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_MEDITATION,
        headers=headers,
        json={"is_meditation_on": 0},
    )
    assert r_patch.status_code == 200, r_patch.text
    patch_body = r_patch.json()
    _assert_success_envelope(patch_body)
    assert patch_body["data"]["is_meditation_on"] == 0


def test_terminal_profile_nap_preference_boundary_validation(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-nap-boundary-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_bad_volume = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_NAP,
        headers=headers,
        json={"nap_volume": 101},
    )
    assert r_bad_volume.status_code == 422


def test_terminal_profile_focus_preference_boundary_validation(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-focus-boundary-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_bad_duration = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_FOCUS,
        headers=headers,
        json={"focus_duration": 0},
    )
    assert r_bad_duration.status_code == 422


def test_terminal_profile_breath_preference_boundary_validation(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-breath-boundary-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_bad_flag = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_BREATH,
        headers=headers,
        json={"is_breath_sound_on": 2},
    )
    assert r_bad_flag.status_code == 422


def test_terminal_profile_meditation_preference_boundary_validation(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-pref-meditation-boundary-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_bad_flag = test_client.patch(
        TERMINAL_PROFILE_PREFERENCE_MEDITATION,
        headers=headers,
        json={"is_meditation_on": 3},
    )
    assert r_bad_flag.status_code == 422


def test_terminal_sleep_record_create_and_latest_echo(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-sleep-record-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    payload = {
        "sleep_start": "2026-04-22 23:00:00",
        "sleep_end": "2026-04-23 07:00:00",
        "plan_duration": 28800,
        "alarm_on": 1,
        "volume": 45,
        "vibration_on": 1,
        "auto_play": 0,
        "score": 90,
    }
    r_create = test_client.post(TERMINAL_SLEEP_RECORD, headers=headers, json=payload)
    assert r_create.status_code == 200, r_create.text
    create_body = r_create.json()
    _assert_success_envelope(create_body)
    created = create_body["data"]
    assert created["real_duration"] == 8 * 60 * 60
    assert created["score"] == 90

    r_latest = test_client.get(TERMINAL_SLEEP_RECORD_LATEST, headers=headers)
    assert r_latest.status_code == 200, r_latest.text
    latest_body = r_latest.json()
    _assert_success_envelope(latest_body)
    latest = latest_body["data"]
    assert latest["id"] == created["id"]
    assert latest["sleep_start"] == created["sleep_start"]
    assert latest["sleep_end"] == created["sleep_end"]
    assert latest["real_duration"] == created["real_duration"]


def test_terminal_sleep_record_boundary_end_before_start(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-sleep-record-boundary-a-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_SLEEP_RECORD,
        headers=headers,
        json={
            "sleep_start": "2026-04-23 07:00:00",
            "sleep_end": "2026-04-23 06:00:00",
            "plan_duration": 3600,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_sleep_record_boundary_duration_too_long(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-sleep-record-boundary-b-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_SLEEP_RECORD,
        headers=headers,
        json={
            "sleep_start": "2026-04-21 00:00:00",
            "sleep_end": "2026-04-23 02:00:00",
            "plan_duration": 100,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_nap_record_create_and_latest_echo(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-nap-record-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    payload = {
        "nap_start": "2026-04-23 13:00:00",
        "nap_end": "2026-04-23 13:30:00",
        "plan_duration": 1800,
        "alarm_on": 1,
        "volume": 35,
        "vibration_on": 1,
        "auto_play": 0,
    }
    r_create = test_client.post(TERMINAL_NAP_RECORD, headers=headers, json=payload)
    assert r_create.status_code == 200, r_create.text
    create_body = r_create.json()
    _assert_success_envelope(create_body)
    created = create_body["data"]
    assert created["real_duration"] == 30 * 60
    assert created["alarm_on"] == 1

    r_latest = test_client.get(TERMINAL_NAP_RECORD_LATEST, headers=headers)
    assert r_latest.status_code == 200, r_latest.text
    latest_body = r_latest.json()
    _assert_success_envelope(latest_body)
    latest = latest_body["data"]
    assert latest["id"] == created["id"]
    assert latest["nap_start"] == created["nap_start"]
    assert latest["nap_end"] == created["nap_end"]
    assert latest["real_duration"] == created["real_duration"]


def test_terminal_nap_record_boundary_end_before_start(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-nap-record-boundary-a-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_NAP_RECORD,
        headers=headers,
        json={
            "nap_start": "2026-04-23 14:00:00",
            "nap_end": "2026-04-23 13:50:00",
            "plan_duration": 600,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_nap_record_boundary_duration_too_long(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-nap-record-boundary-b-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_NAP_RECORD,
        headers=headers,
        json={
            "nap_start": "2026-04-21 00:00:00",
            "nap_end": "2026-04-23 02:00:00",
            "plan_duration": 100,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_focus_record_create_and_latest_echo(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-focus-record-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    payload = {
        "focus_start": "2026-04-23 09:00:00",
        "focus_end": "2026-04-23 09:25:00",
        "plan_duration": 1500,
        "focus_mode": "tomato",
        "tomato_short_rest": 300,
        "tomato_long_rest": 900,
        "is_finished": 1,
    }
    r_create = test_client.post(TERMINAL_FOCUS_RECORD, headers=headers, json=payload)
    assert r_create.status_code == 200, r_create.text
    create_body = r_create.json()
    _assert_success_envelope(create_body)
    created = create_body["data"]
    assert created["real_duration"] == 25 * 60
    assert created["focus_mode"] == "tomato"

    r_latest = test_client.get(TERMINAL_FOCUS_RECORD_LATEST, headers=headers)
    assert r_latest.status_code == 200, r_latest.text
    latest_body = r_latest.json()
    _assert_success_envelope(latest_body)
    latest = latest_body["data"]
    assert latest["id"] == created["id"]
    assert latest["focus_start"] == created["focus_start"]
    assert latest["focus_end"] == created["focus_end"]
    assert latest["real_duration"] == created["real_duration"]


def test_terminal_focus_record_boundary_end_before_start(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-focus-record-boundary-a-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_FOCUS_RECORD,
        headers=headers,
        json={
            "focus_start": "2026-04-23 09:25:00",
            "focus_end": "2026-04-23 09:00:00",
            "plan_duration": 1500,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_focus_record_boundary_duration_too_long(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-focus-record-boundary-b-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_FOCUS_RECORD,
        headers=headers,
        json={
            "focus_start": "2026-04-21 00:00:00",
            "focus_end": "2026-04-23 02:00:00",
            "plan_duration": 100,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_breath_record_create_and_latest_echo(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-breath-record-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    payload = {
        "breath_start": "2026-04-23 10:00:00",
        "breath_end": "2026-04-23 10:08:00",
        "plan_duration": 480,
        "is_breath_guide_on": 1,
        "vibration_on": 1,
    }
    r_create = test_client.post(TERMINAL_BREATH_RECORD, headers=headers, json=payload)
    assert r_create.status_code == 200, r_create.text
    create_body = r_create.json()
    _assert_success_envelope(create_body)
    created = create_body["data"]
    assert created["real_duration"] == 8 * 60
    assert created["vibration_on"] == 1

    r_latest = test_client.get(TERMINAL_BREATH_RECORD_LATEST, headers=headers)
    assert r_latest.status_code == 200, r_latest.text
    latest_body = r_latest.json()
    _assert_success_envelope(latest_body)
    latest = latest_body["data"]
    assert latest["id"] == created["id"]
    assert latest["breath_start"] == created["breath_start"]
    assert latest["breath_end"] == created["breath_end"]
    assert latest["real_duration"] == created["real_duration"]


def test_terminal_breath_record_boundary_end_before_start(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-breath-record-boundary-a-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_BREATH_RECORD,
        headers=headers,
        json={
            "breath_start": "2026-04-23 10:10:00",
            "breath_end": "2026-04-23 10:00:00",
            "plan_duration": 600,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_breath_record_boundary_duration_too_long(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-breath-record-boundary-b-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_BREATH_RECORD,
        headers=headers,
        json={
            "breath_start": "2026-04-21 00:00:00",
            "breath_end": "2026-04-23 02:00:00",
            "plan_duration": 100,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_meditation_record_create_and_latest_echo(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-meditation-record-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])

    payload = {
        "meditation_start": "2026-04-23 06:00:00",
        "meditation_end": "2026-04-23 06:20:00",
        "plan_duration": 1200,
        "is_finished": 1,
    }
    r_create = test_client.post(TERMINAL_MEDITATION_RECORD, headers=headers, json=payload)
    assert r_create.status_code == 200, r_create.text
    create_body = r_create.json()
    _assert_success_envelope(create_body)
    created = create_body["data"]
    assert created["real_duration"] == 20 * 60
    assert created["is_finished"] == 1

    r_latest = test_client.get(TERMINAL_MEDITATION_RECORD_LATEST, headers=headers)
    assert r_latest.status_code == 200, r_latest.text
    latest_body = r_latest.json()
    _assert_success_envelope(latest_body)
    latest = latest_body["data"]
    assert latest["id"] == created["id"]
    assert latest["meditation_start"] == created["meditation_start"]
    assert latest["meditation_end"] == created["meditation_end"]
    assert latest["real_duration"] == created["real_duration"]


def test_terminal_meditation_record_boundary_end_before_start(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-meditation-record-boundary-a-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_MEDITATION_RECORD,
        headers=headers,
        json={
            "meditation_start": "2026-04-23 06:20:00",
            "meditation_end": "2026-04-23 06:00:00",
            "plan_duration": 1200,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


def test_terminal_meditation_record_boundary_duration_too_long(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-meditation-record-boundary-b-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    r_create = test_client.post(
        TERMINAL_MEDITATION_RECORD,
        headers=headers,
        json={
            "meditation_start": "2026-04-21 00:00:00",
            "meditation_end": "2026-04-23 02:00:00",
            "plan_duration": 100,
        },
    )
    assert r_create.status_code >= 400
    body = r_create.json()
    assert body.get("success") is False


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

    r_dashboard = test_client.get(TERMINAL_PROFILE_DASHBOARD, headers=headers)
    assert r_dashboard.status_code == 200, r_dashboard.text
    dashboard_body = r_dashboard.json()
    _assert_success_envelope(dashboard_body)
    dashboard = dashboard_body["data"]
    for key in ("header", "sleep", "meditation", "focus"):
        assert key in dashboard
    assert "days_with_mf" in dashboard["header"]
    assert "avg_quality" in dashboard["sleep"]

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


def test_terminal_cancel_account_marks_cancelled_and_kicks_sessions(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    tokens = _login(test_client, f"pytest-cancel-{uuid.uuid4()}")
    headers = _auth_headers(tokens["access_token"])
    profile = test_client.get(TERMINAL_PROFILE_ME, headers=headers)
    assert profile.status_code == 200, profile.text
    body = profile.json()
    _assert_success_envelope(body)
    terminal_user_id = body["data"]["id"]

    r_cancel = test_client.post(TERMINAL_CANCEL, headers=headers)
    assert r_cancel.status_code == 200, r_cancel.text
    cancel_body = r_cancel.json()
    assert cancel_body.get("success") is True

    # 注销后同 token 访问应失效
    r_me_after = test_client.get(TERMINAL_PROFILE_ME, headers=headers)
    assert r_me_after.status_code == 401

    # 管理端详情展示为“已注销 + is_online=2”
    r_detail = test_client.get(
        f"{TERMINAL_ADMIN_USER_DETAIL}/{terminal_user_id}",
        headers=_auth_headers(admin_token),
    )
    assert r_detail.status_code == 200, r_detail.text
    detail_body = r_detail.json()
    _assert_success_envelope(detail_body)
    basic = detail_body["data"]["basic_info"]
    assert basic["status"] == "2"
    assert basic["is_online"] == 2

    # 管理端列表可通过 online_status=2 查到
    r_list = test_client.get(
        TERMINAL_ADMIN_USER_LIST,
        headers=_auth_headers(admin_token),
        params={"page_no": 1, "page_size": 50, "online_status": "2"},
    )
    assert r_list.status_code == 200, r_list.text
    list_body = r_list.json()
    _assert_success_envelope(list_body)
    items = list_body["data"]["items"]
    matched = [item for item in items if item.get("id") == terminal_user_id]
    assert matched
    assert matched[0]["is_online"] == 2


def test_terminal_admin_user_list_unauthorized(test_client: TestClient) -> None:
    """运营端终端用户列表：未带后台 Token 应 401。"""
    r = test_client.get(TERMINAL_ADMIN_USER_LIST)
    assert r.status_code == 401


def test_terminal_admin_user_detail_unauthorized(test_client: TestClient) -> None:
    r = test_client.get(f"{TERMINAL_ADMIN_USER_DETAIL}/1")
    assert r.status_code == 401


def test_terminal_admin_user_dashboard_unauthorized(test_client: TestClient) -> None:
    r = test_client.get(TERMINAL_ADMIN_USER_DASHBOARD.format(id=1))
    assert r.status_code == 401


def test_terminal_admin_user_dashboard_aggregate_by_target_user(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)

    user1_tokens = _login(test_client, f"pytest-admin-dashboard-u1-{uuid.uuid4()}")
    user1_headers = _auth_headers(user1_tokens["access_token"])
    user1_profile = test_client.get(TERMINAL_PROFILE_ME, headers=user1_headers)
    assert user1_profile.status_code == 200, user1_profile.text
    user1_id = user1_profile.json()["data"]["id"]

    # user1: 写入睡眠/专注/冥想记录
    r_sleep = test_client.post(
        TERMINAL_SLEEP_RECORD,
        headers=user1_headers,
        json={
            "sleep_start": "2026-04-22 22:00:00",
            "sleep_end": "2026-04-23 06:00:00",
            "plan_duration": 28800,
            "score": 80,
        },
    )
    assert r_sleep.status_code == 200, r_sleep.text
    r_focus = test_client.post(
        TERMINAL_FOCUS_RECORD,
        headers=user1_headers,
        json={
            "focus_start": "2026-04-23 09:00:00",
            "focus_end": "2026-04-23 09:30:00",
            "plan_duration": 1800,
        },
    )
    assert r_focus.status_code == 200, r_focus.text
    r_meditation = test_client.post(
        TERMINAL_MEDITATION_RECORD,
        headers=user1_headers,
        json={
            "meditation_start": "2026-04-23 07:00:00",
            "meditation_end": "2026-04-23 07:20:00",
            "plan_duration": 1200,
        },
    )
    assert r_meditation.status_code == 200, r_meditation.text

    # user2: 写入不同记录，验证 admin 查询目标用户不会串数据
    user2_tokens = _login(test_client, f"pytest-admin-dashboard-u2-{uuid.uuid4()}")
    user2_headers = _auth_headers(user2_tokens["access_token"])
    r_sleep_u2 = test_client.post(
        TERMINAL_SLEEP_RECORD,
        headers=user2_headers,
        json={
            "sleep_start": "2026-04-22 20:00:00",
            "sleep_end": "2026-04-23 08:00:00",
            "plan_duration": 43200,
            "score": 50,
        },
    )
    assert r_sleep_u2.status_code == 200, r_sleep_u2.text

    r_dashboard = test_client.get(
        TERMINAL_ADMIN_USER_DASHBOARD.format(id=user1_id),
        headers=_auth_headers(admin_token),
    )
    assert r_dashboard.status_code == 200, r_dashboard.text
    body = r_dashboard.json()
    _assert_success_envelope(body)
    data = body["data"]
    assert data["user_id"] == user1_id
    assert data["overview"]["status"] in ("0", "1", "2")
    assert data["engagement_summary"]["sleep_record_total"] >= 1
    assert data["engagement_summary"]["focus_record_total"] >= 1
    assert data["engagement_summary"]["meditation_record_total"] >= 1
    assert data["interaction_summary"]["favorite_total"] >= 0
    assert "recent_activity" in data


def test_terminal_admin_user_list_filter_by_phone_register_range_status(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    _access_token, terminal_user_id = _login_and_get_terminal_user_id(test_client)
    phone = f"138{str(uuid.uuid4().int % 10_000_0000).zfill(8)}"
    patch_me = test_client.put(
        f"{TERMINAL_ADMIN_USER_UPDATE}/{terminal_user_id}",
        headers=_auth_headers(admin_token),
        json={"phone": phone},
    )
    assert patch_me.status_code == 200, patch_me.text

    # 先封禁，验证状态筛选
    r_ban = test_client.post(
        TERMINAL_ADMIN_USER_BAN.format(id=terminal_user_id),
        headers=_auth_headers(admin_token),
        json={"operator_remark": "test"},
    )
    assert r_ban.status_code == 200, r_ban.text

    now = datetime.now()
    start = (now.replace(hour=0, minute=0, second=0, microsecond=0)).strftime("%Y-%m-%d %H:%M:%S")
    end = (now.replace(hour=23, minute=59, second=59, microsecond=0)).strftime("%Y-%m-%d %H:%M:%S")
    r_list = test_client.get(
        TERMINAL_ADMIN_USER_LIST,
        headers=_auth_headers(admin_token),
        params={
            "page_no": 1,
            "page_size": 50,
            "phone": phone,
            "register_time_start": start,
            "register_time_end": end,
            "status": "1",
        },
    )
    assert r_list.status_code == 200, r_list.text
    body = r_list.json()
    _assert_success_envelope(body)
    assert any(item.get("id") == terminal_user_id for item in body["data"]["items"])


def test_terminal_admin_user_ban_unban_flow(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    _access_token, terminal_user_id = _login_and_get_terminal_user_id(test_client)
    admin_headers = _auth_headers(admin_token)

    r_ban = test_client.post(
        TERMINAL_ADMIN_USER_BAN.format(id=terminal_user_id),
        headers=admin_headers,
        json={"operator_remark": "ban for test", "ban_reason": "abuse"},
    )
    assert r_ban.status_code == 200, r_ban.text
    ban_body = r_ban.json()
    _assert_success_envelope(ban_body)
    assert ban_body["data"]["from_status"] in ("0", "1")
    assert ban_body["data"]["to_status"] == "1"

    r_detail_banned = test_client.get(
        f"{TERMINAL_ADMIN_USER_DETAIL}/{terminal_user_id}",
        headers=admin_headers,
    )
    assert r_detail_banned.status_code == 200, r_detail_banned.text
    assert r_detail_banned.json()["data"]["basic_info"]["status"] == "1"

    r_unban = test_client.post(
        TERMINAL_ADMIN_USER_UNBAN.format(id=terminal_user_id),
        headers=admin_headers,
        json={"operator_remark": "unban for test"},
    )
    assert r_unban.status_code == 200, r_unban.text
    unban_body = r_unban.json()
    _assert_success_envelope(unban_body)
    assert unban_body["data"]["to_status"] == "0"


def test_terminal_admin_user_ban_unban_reject_canceled_user(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    tokens = _login(test_client, f"pytest-ban-cancel-{uuid.uuid4()}")
    user_headers = _auth_headers(tokens["access_token"])
    admin_headers = _auth_headers(admin_token)
    profile = test_client.get(TERMINAL_PROFILE_ME, headers=user_headers)
    assert profile.status_code == 200, profile.text
    terminal_user_id = profile.json()["data"]["id"]

    r_cancel = test_client.post(TERMINAL_CANCEL, headers=user_headers)
    assert r_cancel.status_code == 200, r_cancel.text

    r_ban = test_client.post(
        TERMINAL_ADMIN_USER_BAN.format(id=terminal_user_id),
        headers=admin_headers,
        json={"operator_remark": "ban cancelled user"},
    )
    assert r_ban.status_code >= 400
    assert r_ban.json().get("success") is False


def test_terminal_admin_dashboard_partial_failure_degrade(
    test_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    admin_token = _admin_login(test_client)
    _access_token, terminal_user_id = _login_and_get_terminal_user_id(test_client)
    target_stmt_key = "count(terminal_feedback.id)"
    origin = (
        "app.api.v1.module_ym_app_admin.user_manage.services.dashboard_stats_service."
        "TerminalDashboardStatsService._scalar_with_new_session"
    )
    from app.api.v1.module_ym_app_admin.user_manage.services.dashboard_stats_service import (
        TerminalDashboardStatsService,
    )

    original_func = TerminalDashboardStatsService._scalar_with_new_session

    async def _wrapped(*, db, stmt):
        stmt_text = str(stmt)
        if target_stmt_key in stmt_text:
            raise RuntimeError("mock metric failure")
        return await original_func(db=db, stmt=stmt)

    monkeypatch.setattr(origin, _wrapped)

    r_dashboard = test_client.get(
        TERMINAL_ADMIN_USER_DASHBOARD.format(id=terminal_user_id),
        headers=_auth_headers(admin_token),
    )
    assert r_dashboard.status_code == 200, r_dashboard.text
    body = r_dashboard.json()
    _assert_success_envelope(body)
    assert body["data"]["interaction_summary"]["feedback_total"] == 0


def test_terminal_admin_user_update_unauthorized(test_client: TestClient) -> None:
    r = test_client.put(f"{TERMINAL_ADMIN_USER_UPDATE}/1", json={"nickname": "x"})
    assert r.status_code == 401


def test_terminal_admin_user_delete_unauthorized(test_client: TestClient) -> None:
    r = test_client.request("DELETE", TERMINAL_ADMIN_USER_DELETE, json=[1])
    assert r.status_code == 401


def test_terminal_admin_user_available_unauthorized(test_client: TestClient) -> None:
    r = test_client.patch(TERMINAL_ADMIN_USER_AVAILABLE, json={"ids": [1], "status": "1"})
    assert r.status_code == 401


def test_terminal_phone_bind_not_implemented(test_client: TestClient) -> None:
    """绑定手机号为预留接口：返回业务错误文案。"""
    tokens = _login(test_client, f"pytest-phone-{uuid.uuid4()}")
    r = test_client.post(TERMINAL_PHONE_BIND, headers=_auth_headers(tokens["access_token"]))
    assert r.status_code >= 400
    body = r.json()
    assert body.get("success") is False
    assert "尚未开放" in (body.get("msg") or "")


def test_terminal_phone_code_send_and_login_success(
    test_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        "app.api.v1.module_ym_app_admin.user_manage.services.sms_auth_service.random.randint",
        lambda _a, _b: 1234,
    )
    phone = _make_phone()
    r_send = test_client.post(
        TERMINAL_PHONE_CODE_SEND, json={"phone": phone, "scene": "app_login"}
    )
    assert r_send.status_code == 200, r_send.text
    send_body = r_send.json()
    _assert_success_envelope(send_body)
    assert send_body["data"]["cooldown_seconds"] > 0
    assert send_body["data"]["expire_seconds"] > 0

    r_login = test_client.post(
        TERMINAL_PHONE_LOGIN,
        json={"phone": phone, "code": "1234", "scene": "app_login"},
    )
    assert r_login.status_code == 200, r_login.text
    login_body = r_login.json()
    _assert_success_envelope(login_body)
    token = login_body["data"]["access_token"]
    profile = test_client.get(TERMINAL_PROFILE_ME, headers=_auth_headers(token))
    assert profile.status_code == 200, profile.text
    profile_body = profile.json()
    _assert_success_envelope(profile_body)
    assert profile_body["data"]["phone"] == phone
    assert profile_body["data"]["openid"].startswith("sms_")


def test_terminal_phone_login_invalid_code(test_client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "app.api.v1.module_ym_app_admin.user_manage.services.sms_auth_service.random.randint",
        lambda _a, _b: 6543,
    )
    phone = _make_phone()
    send = test_client.post(TERMINAL_PHONE_CODE_SEND, json={"phone": phone})
    assert send.status_code == 200, send.text
    r_login = test_client.post(
        TERMINAL_PHONE_LOGIN,
        json={"phone": phone, "code": "0000"},
    )
    assert r_login.status_code == 400
    body = r_login.json()
    assert body.get("success") is False
    assert "验证码错误" in (body.get("msg") or "")


def test_terminal_phone_login_code_expired_or_missing(test_client: TestClient) -> None:
    phone = _make_phone()
    r_login = test_client.post(
        TERMINAL_PHONE_LOGIN,
        json={"phone": phone, "code": "1234"},
    )
    assert r_login.status_code == 400
    body = r_login.json()
    assert body.get("success") is False
    assert "验证码已过期" in (body.get("msg") or "")


def test_terminal_phone_code_send_too_frequent(test_client: TestClient) -> None:
    phone = _make_phone()
    first = test_client.post(TERMINAL_PHONE_CODE_SEND, json={"phone": phone})
    assert first.status_code == 200, first.text

    second = test_client.post(TERMINAL_PHONE_CODE_SEND, json={"phone": phone})
    assert second.status_code == 400
    body = second.json()
    assert body.get("success") is False
    assert "发送过于频繁" in (body.get("msg") or "")


def test_behavior_payload_filters_unknown_fields() -> None:
    fake_user = SimpleNamespace(id=7, openid="mock_openid_123456", nickname="tester")
    payload = TerminalBehaviorLogEventService.build_behavior_payload(
        behavior_type=BEHAVIOR_LOGIN,
        specific_user=fake_user,
        resource_dict={
            "session_id": "sess_x",
            "login_type": "miniapp",
            "login_time": datetime(2026, 4, 20, 12, 0, 0),
            "unknown_key": "should_be_filtered",
        },
    )

    assert payload["user_id"] == 7
    assert payload["session_id"] == "sess_x"
    assert payload["login_type"] == "miniapp"
    assert payload["login_time"] == datetime(2026, 4, 20, 12, 0, 0)
    assert "unknown_key" not in payload


def test_behavior_payload_requires_required_fields() -> None:
    fake_user = SimpleNamespace(id=8, openid="mock_openid_654321", nickname="tester2")
    with pytest.raises(CustomException):
        TerminalBehaviorLogEventService.build_behavior_payload(
            behavior_type=BEHAVIOR_LOGIN,
            specific_user=fake_user,
            resource_dict={"session_id": "sess_y", "login_time": ""},
        )


def test_terminal_login_writes_login_log_record(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    tokens = _login(test_client, f"pytest-login-log-{uuid.uuid4()}")
    profile = test_client.get(TERMINAL_PROFILE_ME, headers=_auth_headers(tokens["access_token"]))
    assert profile.status_code == 200, profile.text
    profile_body = profile.json()
    _assert_success_envelope(profile_body)
    terminal_user_id = profile_body["data"]["id"]

    r = test_client.get(
        TERMINAL_ADMIN_USER_LOGIN_LOGS.format(id=terminal_user_id),
        headers=_auth_headers(admin_token),
        params={"page_no": 1, "page_size": 10, "login_type": "miniapp"},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    _assert_success_envelope(body)
    page = body["data"]
    assert page["total"] >= 1
    assert len(page["items"]) >= 1
    assert any(item.get("login_type") == "miniapp" for item in page["items"])


def test_terminal_admin_user_detail_aggregate_shape(test_client: TestClient) -> None:
    """用户详情聚合结构：返回基础信息、主页偏好、功能使用三大区块。"""
    admin_token = _admin_login(test_client)
    tokens = _login(test_client, f"pytest-detail-{uuid.uuid4()}")
    profile = test_client.get(TERMINAL_PROFILE_ME, headers=_auth_headers(tokens["access_token"]))
    assert profile.status_code == 200, profile.text
    profile_body = profile.json()
    _assert_success_envelope(profile_body)
    terminal_user_id = profile_body["data"]["id"]

    r = test_client.get(
        f"{TERMINAL_ADMIN_USER_DETAIL}/{terminal_user_id}",
        headers=_auth_headers(admin_token),
    )
    assert r.status_code == 200, r.text
    body = r.json()
    _assert_success_envelope(body)
    data = body["data"]

    assert "basic_info" in data
    assert "homepage_preference" in data
    assert "function_usage" in data

    basic = data["basic_info"]
    assert basic["id"] == terminal_user_id
    assert "member_account" in basic
    assert "register_source" in basic
    assert "register_location" in basic
    assert "last_login_location" in basic
    assert "is_online" in basic

    homepage = data["homepage_preference"]
    for key in (
        "home_background_image",
        "selected_sound_id",
        "sleep_enabled",
        "nap_enabled",
        "focus_enabled",
        "breath_enabled",
        "meditation_enabled",
        "mix_play_enabled",
    ):
        assert key in homepage

    usage = data["function_usage"]
    for section in ("sleep", "nap", "focus", "breath"):
        assert section in usage


def test_terminal_trigger_favorite_log_and_query(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    access_token, terminal_user_id = _login_and_get_terminal_user_id(test_client)

    sound_id = int(uuid.uuid4().int % 1_000_000) + 1
    r_trigger = test_client.post(
        TERMINAL_BEHAVIOR_FAVORITE,
        headers=_auth_headers(access_token),
        json={"sound_id": sound_id, "action": 1},
    )
    assert r_trigger.status_code == 200, r_trigger.text
    trigger_body = r_trigger.json()
    _assert_success_envelope(trigger_body)
    assert trigger_body["data"].get("log_id")

    r_query = test_client.get(
        TERMINAL_ADMIN_USER_FAVORITE_LOGS.format(id=terminal_user_id),
        headers=_auth_headers(admin_token),
        params={"page_no": 1, "page_size": 10, "action": 1},
    )
    assert r_query.status_code == 200, r_query.text
    query_body = r_query.json()
    _assert_success_envelope(query_body)
    assert query_body["data"]["total"] >= 1
    assert any(item.get("action") == 1 for item in query_body["data"]["items"])


def test_terminal_trigger_play_log_and_query(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    access_token, terminal_user_id = _login_and_get_terminal_user_id(test_client)

    sound_id = int(uuid.uuid4().int % 1_000_000) + 1
    r_trigger = test_client.post(
        TERMINAL_BEHAVIOR_PLAY,
        headers=_auth_headers(access_token),
        json={"sound_id": sound_id, "progress": 15, "duration": 120},
    )
    assert r_trigger.status_code == 200, r_trigger.text
    trigger_body = r_trigger.json()
    _assert_success_envelope(trigger_body)
    assert trigger_body["data"].get("log_id")

    r_query = test_client.get(
        TERMINAL_ADMIN_USER_PLAY_LOGS.format(id=terminal_user_id),
        headers=_auth_headers(admin_token),
        params={"page_no": 1, "page_size": 10},
    )
    assert r_query.status_code == 200, r_query.text
    query_body = r_query.json()
    _assert_success_envelope(query_body)
    assert query_body["data"]["total"] >= 1
    assert any((item.get("duration") or 0) >= 120 for item in query_body["data"]["items"])


def test_terminal_trigger_browse_log_and_query(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    access_token, terminal_user_id = _login_and_get_terminal_user_id(test_client)

    sound_id = int(uuid.uuid4().int % 1_000_000) + 1
    r_trigger = test_client.post(
        TERMINAL_BEHAVIOR_BROWSE,
        headers=_auth_headers(access_token),
        json={"sound_id": sound_id},
    )
    assert r_trigger.status_code == 200, r_trigger.text
    trigger_body = r_trigger.json()
    _assert_success_envelope(trigger_body)
    assert trigger_body["data"].get("log_id")

    r_query = test_client.get(
        TERMINAL_ADMIN_USER_BROWSE_LOGS.format(id=terminal_user_id),
        headers=_auth_headers(admin_token),
        params={"page_no": 1, "page_size": 10},
    )
    assert r_query.status_code == 200, r_query.text
    query_body = r_query.json()
    _assert_success_envelope(query_body)
    assert query_body["data"]["total"] >= 1
    assert any(item.get("sound_id") == sound_id for item in query_body["data"]["items"])


def test_terminal_trigger_share_log_and_query_without_share_type(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    access_token, terminal_user_id = _login_and_get_terminal_user_id(test_client)

    sound_id = int(uuid.uuid4().int % 1_000_000) + 1
    r_trigger = test_client.post(
        TERMINAL_BEHAVIOR_SHARE,
        headers=_auth_headers(access_token),
        json={"sound_id": sound_id},
    )
    assert r_trigger.status_code == 200, r_trigger.text
    trigger_body = r_trigger.json()
    _assert_success_envelope(trigger_body)
    assert trigger_body["data"].get("log_id")

    r_query = test_client.get(
        TERMINAL_ADMIN_USER_SHARE_LOGS.format(id=terminal_user_id),
        headers=_auth_headers(admin_token),
        params={"page_no": 1, "page_size": 10},
    )
    assert r_query.status_code == 200, r_query.text
    query_body = r_query.json()
    _assert_success_envelope(query_body)
    assert query_body["data"]["total"] >= 1
    assert any(item.get("sound_id") == sound_id for item in query_body["data"]["items"])


def test_terminal_trigger_favorite_invalid_action_returns_422(test_client: TestClient) -> None:
    access_token, _terminal_user_id = _login_and_get_terminal_user_id(test_client)
    r_trigger = test_client.post(
        TERMINAL_BEHAVIOR_FAVORITE,
        headers=_auth_headers(access_token),
        json={"sound_id": 100, "action": 3},
    )
    assert r_trigger.status_code == 422


def test_terminal_behavior_query_endpoints_unauthorized(test_client: TestClient) -> None:
    assert test_client.get(TERMINAL_BEHAVIOR_FAVORITE_LIST).status_code == 401
    assert test_client.get(TERMINAL_BEHAVIOR_HISTORY_PLAY).status_code == 401
    assert test_client.get(TERMINAL_BEHAVIOR_HISTORY_BROWSE).status_code == 401


def test_terminal_behavior_favorite_list_reflects_latest_action(test_client: TestClient) -> None:
    access_token, _terminal_user_id = _login_and_get_terminal_user_id(test_client)
    headers = _auth_headers(access_token)
    sound_id = int(uuid.uuid4().int % 1_000_000) + 1

    r_fav = test_client.post(
        TERMINAL_BEHAVIOR_FAVORITE,
        headers=headers,
        json={"sound_id": sound_id, "action": 1, "sound_name": "rain"},
    )
    assert r_fav.status_code == 200, r_fav.text
    r_cancel = test_client.post(
        TERMINAL_BEHAVIOR_FAVORITE,
        headers=headers,
        json={"sound_id": sound_id, "action": 2, "sound_name": "rain"},
    )
    assert r_cancel.status_code == 200, r_cancel.text
    r_refav = test_client.post(
        TERMINAL_BEHAVIOR_FAVORITE,
        headers=headers,
        json={"sound_id": sound_id, "action": 1, "sound_name": "rain-2"},
    )
    assert r_refav.status_code == 200, r_refav.text

    r_list = test_client.get(
        TERMINAL_BEHAVIOR_FAVORITE_LIST,
        headers=headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_list.status_code == 200, r_list.text
    body = r_list.json()
    _assert_success_envelope(body)
    items = body["data"]["items"]
    matched = [item for item in items if item.get("sound_id") == sound_id]
    assert matched
    assert matched[0]["sound_name"] == "rain-2"


def test_terminal_behavior_history_play_and_browse_list(test_client: TestClient) -> None:
    access_token, _terminal_user_id = _login_and_get_terminal_user_id(test_client)
    headers = _auth_headers(access_token)
    sound_id = int(uuid.uuid4().int % 1_000_000) + 1

    r_play = test_client.post(
        TERMINAL_BEHAVIOR_PLAY,
        headers=headers,
        json={"sound_id": sound_id, "progress": 66, "duration": 360, "sound_name": "focus"},
    )
    assert r_play.status_code == 200, r_play.text
    r_browse = test_client.post(
        TERMINAL_BEHAVIOR_BROWSE,
        headers=headers,
        json={"sound_id": sound_id, "sound_name": "focus"},
    )
    assert r_browse.status_code == 200, r_browse.text

    r_play_history = test_client.get(
        TERMINAL_BEHAVIOR_HISTORY_PLAY,
        headers=headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_play_history.status_code == 200, r_play_history.text
    play_body = r_play_history.json()
    _assert_success_envelope(play_body)
    assert any(item.get("sound_id") == sound_id for item in play_body["data"]["items"])

    r_browse_history = test_client.get(
        TERMINAL_BEHAVIOR_HISTORY_BROWSE,
        headers=headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_browse_history.status_code == 200, r_browse_history.text
    browse_body = r_browse_history.json()
    _assert_success_envelope(browse_body)
    assert any(item.get("sound_id") == sound_id for item in browse_body["data"]["items"])


def test_terminal_history_list_dedup_and_filters(test_client: TestClient) -> None:
    access_token, _terminal_user_id = _login_and_get_terminal_user_id(test_client)
    headers = _auth_headers(access_token)
    sound_id = int(uuid.uuid4().int % 1_000_000) + 1

    r_browse_1 = test_client.post(
        TERMINAL_BEHAVIOR_BROWSE,
        headers=headers,
        json={
            "sound_id": sound_id,
            "sound_name": "first-title",
            "resource_type": "SOUND",
            "resource_id": str(sound_id),
            "resource_title": "first-title",
            "resource_cover_url": "https://cdn.example.com/first.png",
            "category_code": "scene",
        },
    )
    assert r_browse_1.status_code == 200, r_browse_1.text

    r_browse_2 = test_client.post(
        TERMINAL_BEHAVIOR_BROWSE,
        headers=headers,
        json={
            "sound_id": sound_id,
            "sound_name": "second-title",
            "resource_type": "SOUND",
            "resource_id": str(sound_id),
            "resource_title": "second-title",
            "resource_cover_url": "https://cdn.example.com/second.png",
            "category_code": "scene",
        },
    )
    assert r_browse_2.status_code == 200, r_browse_2.text

    r_play = test_client.post(
        TERMINAL_BEHAVIOR_PLAY,
        headers=headers,
        json={
            "sound_id": sound_id,
            "progress": 88,
            "duration": 360,
            "resource_type": "SOUND",
            "resource_id": str(sound_id),
            "resource_title": "play-title",
            "resource_cover_url": "https://cdn.example.com/play.png",
            "category_code": "scene",
        },
    )
    assert r_play.status_code == 200, r_play.text

    r_history_all = test_client.get(
        TERMINAL_HISTORY_LIST,
        headers=headers,
        params={"page_no": 1, "page_size": 50},
    )
    assert r_history_all.status_code == 200, r_history_all.text
    body_all = r_history_all.json()
    _assert_success_envelope(body_all)
    items_all = body_all["data"]["items"]
    matched = [
        item
        for item in items_all
        if item.get("resource_type") == "SOUND" and item.get("resource_id") == str(sound_id)
    ]
    assert len(matched) == 1
    assert matched[0]["resource_title"] == "play-title"
    assert matched[0]["resource_cover_url"] == "https://cdn.example.com/play.png"
    assert matched[0]["last_action_type"] == "PLAY"
    assert matched[0]["last_play_progress"] == 88

    r_history_browse = test_client.get(
        TERMINAL_HISTORY_LIST,
        headers=headers,
        params={"page_no": 1, "page_size": 50, "action_type": "browse"},
    )
    assert r_history_browse.status_code == 200, r_history_browse.text
    browse_items = r_history_browse.json()["data"]["items"]
    assert all(item.get("last_action_type") == "BROWSE" for item in browse_items)

    r_history_filter = test_client.get(
        TERMINAL_HISTORY_LIST,
        headers=headers,
        params={"page_no": 1, "page_size": 50, "resource_type": "SOUND"},
    )
    assert r_history_filter.status_code == 200, r_history_filter.text
    filtered_items = r_history_filter.json()["data"]["items"]
    assert all(item.get("resource_type") == "SOUND" for item in filtered_items)

    r_delete_filter = test_client.delete(
        TERMINAL_HISTORY_DELETE,
        headers=headers,
        params={"resource_type": "SOUND", "resource_id": str(sound_id)},
    )
    assert r_delete_filter.status_code == 200, r_delete_filter.text

    r_after = test_client.get(
        TERMINAL_HISTORY_LIST,
        headers=headers,
        params={"page_no": 1, "page_size": 50, "resource_type": "SOUND"},
    )
    assert r_after.status_code == 200, r_after.text
    after_items = r_after.json()["data"]["items"]
    assert all(item.get("resource_id") != str(sound_id) for item in after_items)


def test_terminal_history_latest_upsert_failure_non_blocking(
    test_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    access_token, _terminal_user_id = _login_and_get_terminal_user_id(test_client)
    headers = _auth_headers(access_token)

    async def _raise_upsert(*_args, **_kwargs):
        raise RuntimeError("mock upsert failure")

    monkeypatch.setattr(
        "app.api.v1.module_ym_app_admin.user_manage.repositories.history_latest_repository.UserHistoryLatestCRUD.upsert_latest",
        _raise_upsert,
    )

    r_browse = test_client.post(
        TERMINAL_BEHAVIOR_BROWSE,
        headers=headers,
        json={"sound_id": int(uuid.uuid4().int % 1_000_000) + 1, "sound_name": "safe-fail"},
    )
    assert r_browse.status_code == 200, r_browse.text
    _assert_success_envelope(r_browse.json())


def test_terminal_favorite_restful_flow_and_filter(test_client: TestClient) -> None:
    access_token, _terminal_user_id = _login_and_get_terminal_user_id(test_client)
    headers = _auth_headers(access_token)
    sound_resource_id = str(int(uuid.uuid4().int % 1_000_000) + 1)
    meditation_resource_id = f"med-{uuid.uuid4().hex[:8]}"

    r_favorite_sound = test_client.post(
        TERMINAL_FAVORITE,
        headers=headers,
        json={
            "resource_type": "SOUND",
            "resource_id": sound_resource_id,
            "resource_title": "Rain Sleep",
            "resource_cover_url": "https://cdn.example.com/sound-cover.png",
        },
    )
    assert r_favorite_sound.status_code == 200, r_favorite_sound.text
    _assert_success_envelope(r_favorite_sound.json())

    r_favorite_meditation = test_client.post(
        TERMINAL_FAVORITE,
        headers=headers,
        json={
            "resource_type": "MEDITATION",
            "resource_id": meditation_resource_id,
            "resource_title": "Calm Meditation",
            "resource_cover_url": "https://cdn.example.com/med-cover.png",
        },
    )
    assert r_favorite_meditation.status_code == 200, r_favorite_meditation.text
    _assert_success_envelope(r_favorite_meditation.json())

    r_sound_list = test_client.get(
        TERMINAL_FAVORITE_LIST,
        headers=headers,
        params={"page_no": 1, "page_size": 50, "resource_type": "SOUND"},
    )
    assert r_sound_list.status_code == 200, r_sound_list.text
    sound_items = r_sound_list.json()["data"]["items"]
    assert any(
        item.get("resource_type") == "SOUND" and item.get("resource_id") == sound_resource_id
        for item in sound_items
    )

    r_delete_once = test_client.delete(
        TERMINAL_FAVORITE,
        headers=headers,
        params={"resource_type": "SOUND", "resource_id": sound_resource_id},
    )
    assert r_delete_once.status_code == 200, r_delete_once.text
    assert r_delete_once.json().get("success") is True

    r_delete_twice = test_client.delete(
        TERMINAL_FAVORITE,
        headers=headers,
        params={"resource_type": "SOUND", "resource_id": sound_resource_id},
    )
    assert r_delete_twice.status_code == 200, r_delete_twice.text
    assert r_delete_twice.json().get("success") is True

    r_sound_list_after = test_client.get(
        TERMINAL_FAVORITE_LIST,
        headers=headers,
        params={"page_no": 1, "page_size": 50, "resource_type": "SOUND"},
    )
    assert r_sound_list_after.status_code == 200, r_sound_list_after.text
    sound_items_after = r_sound_list_after.json()["data"]["items"]
    assert all(item.get("resource_id") != sound_resource_id for item in sound_items_after)


def test_terminal_admin_message_unauthorized(test_client: TestClient) -> None:
    r = test_client.get(TERMINAL_ADMIN_MESSAGE_LIST)
    assert r.status_code == 401


def test_terminal_admin_message_crud_publish_offline_delete_rule(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    headers = _auth_headers(admin_token)
    _, target_user_id = _login_and_get_terminal_user_id(test_client)

    r_create = test_client.post(
        TERMINAL_ADMIN_MESSAGE,
        headers=headers,
        json={
            "title": "m1",
            "content": "hello message",
            "publish_scope": "USER",
            "target_user_id": target_user_id,
        },
    )
    assert r_create.status_code == 200, r_create.text
    create_body = r_create.json()
    _assert_success_envelope(create_body)
    message_id = create_body["data"]["id"]
    assert create_body["data"]["publish_status"] == 0

    r_bad_scope = test_client.post(
        TERMINAL_ADMIN_MESSAGE,
        headers=headers,
        json={
            "title": "m2",
            "content": "scope invalid",
            "publish_scope": "USER",
        },
    )
    assert r_bad_scope.status_code == 422

    r_list = test_client.get(
        TERMINAL_ADMIN_MESSAGE_LIST,
        headers=headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_list.status_code == 200, r_list.text
    list_body = r_list.json()
    _assert_success_envelope(list_body)
    assert any(item.get("id") == message_id for item in list_body["data"]["items"])

    r_publish = test_client.post(f"{TERMINAL_ADMIN_MESSAGE}/{message_id}/publish", headers=headers)
    assert r_publish.status_code == 200, r_publish.text
    publish_body = r_publish.json()
    _assert_success_envelope(publish_body)
    assert publish_body["data"]["publish_status"] == 1

    r_delete_published = test_client.delete(f"{TERMINAL_ADMIN_MESSAGE}/{message_id}", headers=headers)
    assert r_delete_published.status_code >= 400
    delete_body = r_delete_published.json()
    assert delete_body.get("success") is False

    r_offline = test_client.post(f"{TERMINAL_ADMIN_MESSAGE}/{message_id}/offline", headers=headers)
    assert r_offline.status_code == 200, r_offline.text
    offline_body = r_offline.json()
    _assert_success_envelope(offline_body)
    assert offline_body["data"]["publish_status"] == 2

    r_delete = test_client.delete(f"{TERMINAL_ADMIN_MESSAGE}/{message_id}", headers=headers)
    assert r_delete.status_code == 200, r_delete.text
    assert r_delete.json().get("success") is True


def test_terminal_client_message_unauthorized(test_client: TestClient) -> None:
    assert test_client.get(TERMINAL_CLIENT_MESSAGE_LIST).status_code == 401
    assert test_client.get(TERMINAL_CLIENT_MESSAGE_UNREAD_COUNT).status_code == 401
    assert (
        test_client.post(TERMINAL_CLIENT_MESSAGE_READ.format(id=1)).status_code == 401
    )


def test_terminal_client_message_list_read_and_unread_count(test_client: TestClient) -> None:
    admin_token = _admin_login(test_client)
    admin_headers = _auth_headers(admin_token)

    user1_tokens = _login(test_client, f"pytest-msg-u1-{uuid.uuid4()}")
    user1_headers = _auth_headers(user1_tokens["access_token"])
    user1_me = test_client.get(TERMINAL_PROFILE_ME, headers=user1_headers)
    assert user1_me.status_code == 200, user1_me.text
    user1_id = user1_me.json()["data"]["id"]

    user2_tokens = _login(test_client, f"pytest-msg-u2-{uuid.uuid4()}")
    user2_headers = _auth_headers(user2_tokens["access_token"])
    user2_me = test_client.get(TERMINAL_PROFILE_ME, headers=user2_headers)
    assert user2_me.status_code == 200, user2_me.text
    user2_id = user2_me.json()["data"]["id"]

    r_all = test_client.post(
        TERMINAL_ADMIN_MESSAGE,
        headers=admin_headers,
        json={"title": "all", "content": "all-content", "publish_scope": "ALL"},
    )
    assert r_all.status_code == 200, r_all.text
    msg_all_id = r_all.json()["data"]["id"]
    assert test_client.post(
        f"{TERMINAL_ADMIN_MESSAGE}/{msg_all_id}/publish", headers=admin_headers
    ).status_code == 200

    r_u1 = test_client.post(
        TERMINAL_ADMIN_MESSAGE,
        headers=admin_headers,
        json={
            "title": "u1",
            "content": "u1-content",
            "publish_scope": "USER",
            "target_user_id": user1_id,
        },
    )
    assert r_u1.status_code == 200, r_u1.text
    msg_u1_id = r_u1.json()["data"]["id"]
    assert test_client.post(
        f"{TERMINAL_ADMIN_MESSAGE}/{msg_u1_id}/publish", headers=admin_headers
    ).status_code == 200

    r_u2 = test_client.post(
        TERMINAL_ADMIN_MESSAGE,
        headers=admin_headers,
        json={
            "title": "u2",
            "content": "u2-content",
            "publish_scope": "USER",
            "target_user_id": user2_id,
        },
    )
    assert r_u2.status_code == 200, r_u2.text
    msg_u2_id = r_u2.json()["data"]["id"]
    assert test_client.post(
        f"{TERMINAL_ADMIN_MESSAGE}/{msg_u2_id}/publish", headers=admin_headers
    ).status_code == 200

    r_draft = test_client.post(
        TERMINAL_ADMIN_MESSAGE,
        headers=admin_headers,
        json={"title": "draft", "content": "draft-content", "publish_scope": "ALL"},
    )
    assert r_draft.status_code == 200, r_draft.text

    r_offline = test_client.post(
        TERMINAL_ADMIN_MESSAGE,
        headers=admin_headers,
        json={"title": "offline", "content": "offline-content", "publish_scope": "ALL"},
    )
    assert r_offline.status_code == 200, r_offline.text
    msg_offline_id = r_offline.json()["data"]["id"]
    assert test_client.post(
        f"{TERMINAL_ADMIN_MESSAGE}/{msg_offline_id}/publish", headers=admin_headers
    ).status_code == 200
    assert test_client.post(
        f"{TERMINAL_ADMIN_MESSAGE}/{msg_offline_id}/offline", headers=admin_headers
    ).status_code == 200

    r_u1_list = test_client.get(
        TERMINAL_CLIENT_MESSAGE_LIST,
        headers=user1_headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_u1_list.status_code == 200, r_u1_list.text
    u1_body = r_u1_list.json()
    _assert_success_envelope(u1_body)
    u1_items = u1_body["data"]["items"]
    u1_ids = {item["id"] for item in u1_items}
    assert msg_all_id in u1_ids
    assert msg_u1_id in u1_ids
    assert msg_u2_id not in u1_ids
    assert msg_offline_id not in u1_ids
    assert all(item["is_read"] == 0 for item in u1_items if item["id"] in (msg_all_id, msg_u1_id))

    r_unread_before = test_client.get(TERMINAL_CLIENT_MESSAGE_UNREAD_COUNT, headers=user1_headers)
    assert r_unread_before.status_code == 200, r_unread_before.text
    assert r_unread_before.json()["data"]["unread_count"] >= 2

    r_read_once = test_client.post(
        TERMINAL_CLIENT_MESSAGE_READ.format(id=msg_u1_id), headers=user1_headers
    )
    assert r_read_once.status_code == 200, r_read_once.text
    r_read_twice = test_client.post(
        TERMINAL_CLIENT_MESSAGE_READ.format(id=msg_u1_id), headers=user1_headers
    )
    assert r_read_twice.status_code == 200, r_read_twice.text

    r_u1_after = test_client.get(
        TERMINAL_CLIENT_MESSAGE_LIST,
        headers=user1_headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_u1_after.status_code == 200, r_u1_after.text
    after_items = r_u1_after.json()["data"]["items"]
    after_map = {item["id"]: item for item in after_items}
    assert after_map[msg_u1_id]["is_read"] == 1

    r_unread_after = test_client.get(TERMINAL_CLIENT_MESSAGE_UNREAD_COUNT, headers=user1_headers)
    assert r_unread_after.status_code == 200, r_unread_after.text
    assert r_unread_after.json()["data"]["unread_count"] >= 1

    r_read_forbidden = test_client.post(
        TERMINAL_CLIENT_MESSAGE_READ.format(id=msg_u2_id), headers=user1_headers
    )
    assert r_read_forbidden.status_code >= 400
    assert r_read_forbidden.json().get("success") is False


def test_terminal_feedback_unauthorized(test_client: TestClient) -> None:
    assert test_client.post(TERMINAL_FEEDBACK, json={"content": "x"}).status_code == 401
    assert test_client.get(TERMINAL_FEEDBACK_LIST).status_code == 401
    assert test_client.get(TERMINAL_ADMIN_FEEDBACK_LIST).status_code == 401


def test_terminal_feedback_client_and_admin_flow(test_client: TestClient) -> None:
    user1_tokens = _login(test_client, f"pytest-feedback-u1-{uuid.uuid4()}")
    user1_headers = _auth_headers(user1_tokens["access_token"])
    user2_tokens = _login(test_client, f"pytest-feedback-u2-{uuid.uuid4()}")
    user2_headers = _auth_headers(user2_tokens["access_token"])
    admin_headers = _auth_headers(_admin_login(test_client))

    r_invalid = test_client.post(
        TERMINAL_FEEDBACK,
        headers=user1_headers,
        json={"content": ""},
    )
    assert r_invalid.status_code == 422

    r_u1 = test_client.post(
        TERMINAL_FEEDBACK,
        headers=user1_headers,
        json={
            "content": "u1 feedback",
            "image_url": "https://example.com/a.png",
            "feedback_type": "bug",
            "app_source_path": "睡眠>森林详情页",
            "device_info": "iPhone 11 iOS12.2",
        },
    )
    assert r_u1.status_code == 200, r_u1.text
    u1_feedback_id = r_u1.json()["data"]["id"]
    assert r_u1.json()["data"]["feedback_status"] == "UNREAD"
    assert r_u1.json()["data"]["feedback_type"] == "BUG"
    assert r_u1.json()["data"]["app_source_path"] == "睡眠>森林详情页"
    assert r_u1.json()["data"]["device_info"] == "iPhone 11 iOS12.2"

    r_u2 = test_client.post(
        TERMINAL_FEEDBACK,
        headers=user2_headers,
        json={"content": "u2 feedback"},
    )
    assert r_u2.status_code == 200, r_u2.text
    u2_feedback_id = r_u2.json()["data"]["id"]

    r_my_list = test_client.get(TERMINAL_FEEDBACK_LIST, headers=user1_headers)
    assert r_my_list.status_code == 200, r_my_list.text
    my_items = r_my_list.json()["data"]
    my_ids = {item["id"] for item in my_items}
    assert u1_feedback_id in my_ids
    assert u2_feedback_id not in my_ids

    r_admin_list = test_client.get(
        TERMINAL_ADMIN_FEEDBACK_LIST,
        headers=admin_headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_admin_list.status_code == 200, r_admin_list.text
    admin_items = r_admin_list.json()["data"]["items"]
    assert any(item["id"] == u1_feedback_id for item in admin_items)
    assert any(item["id"] == u2_feedback_id for item in admin_items)

    r_read = test_client.post(
        TERMINAL_ADMIN_FEEDBACK_READ.format(id=u1_feedback_id),
        headers=admin_headers,
    )
    assert r_read.status_code == 200, r_read.text
    assert r_read.json()["data"]["feedback_status"] == "READ"

    r_reply = test_client.post(
        TERMINAL_ADMIN_FEEDBACK_REPLY.format(id=u1_feedback_id),
        headers=admin_headers,
        json={"reply_content": "我们已修复并优化体验，感谢反馈"},
    )
    assert r_reply.status_code == 200, r_reply.text
    assert r_reply.json()["data"]["feedback_status"] == "REPLIED"
    assert r_reply.json()["data"]["reply_content"] == "我们已修复并优化体验，感谢反馈"

    r_reply_again = test_client.post(
        TERMINAL_ADMIN_FEEDBACK_REPLY.format(id=u1_feedback_id),
        headers=admin_headers,
        json={"reply_content": "再次回复"},
    )
    assert r_reply_again.status_code >= 400
    assert r_reply_again.json().get("success") is False

    r_filtered = test_client.get(
        TERMINAL_ADMIN_FEEDBACK_LIST,
        headers=admin_headers,
        params={"page_no": 1, "page_size": 20, "feedback_status": "REPLIED"},
    )
    assert r_filtered.status_code == 200, r_filtered.text
    filtered_items = r_filtered.json()["data"]["items"]
    assert any(item["id"] == u1_feedback_id for item in filtered_items)

    r_u1_msg_list = test_client.get(
        TERMINAL_CLIENT_MESSAGE_LIST,
        headers=user1_headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_u1_msg_list.status_code == 200, r_u1_msg_list.text
    _assert_success_envelope(r_u1_msg_list.json())
    assert any(
        item.get("message_type") == "FEEDBACK_REPLY"
        for item in r_u1_msg_list.json()["data"]["items"]
    )


def test_terminal_device_unauthorized(test_client: TestClient) -> None:
    assert test_client.post(TERMINAL_DEVICE_BIND, json={}).status_code == 401
    assert test_client.post(TERMINAL_DEVICE_UNBIND, json={"device_id": 1}).status_code == 401
    assert test_client.get(TERMINAL_DEVICE_LIST).status_code == 401
    assert test_client.get(TERMINAL_ADMIN_DEVICE_LIST).status_code == 401


def test_terminal_device_bind_unbind_and_list_flow(test_client: TestClient) -> None:
    user1_tokens = _login(test_client, f"pytest-device-u1-{uuid.uuid4()}")
    user1_headers = _auth_headers(user1_tokens["access_token"])
    user2_tokens = _login(test_client, f"pytest-device-u2-{uuid.uuid4()}")
    user2_headers = _auth_headers(user2_tokens["access_token"])
    admin_headers = _auth_headers(_admin_login(test_client))

    r_bind = test_client.post(
        TERMINAL_DEVICE_BIND,
        headers=user1_headers,
        json={"device_sn": "SN-U1-001", "device_type": "SLEEP_BOX", "status": "ONLINE"},
    )
    assert r_bind.status_code == 200, r_bind.text
    bind_body = r_bind.json()
    _assert_success_envelope(bind_body)
    device_id = bind_body["data"]["id"]

    r_my_list = test_client.get(TERMINAL_DEVICE_LIST, headers=user1_headers)
    assert r_my_list.status_code == 200, r_my_list.text
    my_items = r_my_list.json()["data"]
    assert any(item["id"] == device_id for item in my_items)

    r_idor_unbind = test_client.post(
        TERMINAL_DEVICE_UNBIND,
        headers=user2_headers,
        json={"device_id": device_id},
    )
    assert r_idor_unbind.status_code >= 400
    assert r_idor_unbind.json().get("success") is False

    r_unbind = test_client.post(
        TERMINAL_DEVICE_UNBIND,
        headers=user1_headers,
        json={"device_id": device_id},
    )
    assert r_unbind.status_code == 200, r_unbind.text

    r_after = test_client.get(TERMINAL_DEVICE_LIST, headers=user1_headers)
    assert r_after.status_code == 200, r_after.text
    after_items = r_after.json()["data"]
    assert all(item["id"] != device_id for item in after_items)

    r_admin = test_client.get(
        TERMINAL_ADMIN_DEVICE_LIST,
        headers=admin_headers,
        params={"page_no": 1, "page_size": 20},
    )
    assert r_admin.status_code == 200, r_admin.text
    _assert_success_envelope(r_admin.json())


def test_terminal_daily_recommend_unauthorized(test_client: TestClient) -> None:
    r = test_client.get(TERMINAL_DAILY_RECOMMEND_TODAY)
    assert r.status_code == 401


def test_terminal_daily_recommend_authorized_returns_shape(test_client: TestClient) -> None:
    tokens = _login(test_client, f"pytest-daily-{uuid.uuid4()}")
    r = test_client.get(
        TERMINAL_DAILY_RECOMMEND_TODAY,
        headers=_auth_headers(tokens["access_token"]),
    )
    assert r.status_code == 200, r.text
    body = r.json()
    _assert_success_envelope(body)
    data = body["data"]
    for key in ("title", "content", "image", "author", "source", "is_dummy", "effect_date"):
        assert key in data
    assert data["source"] in {"db", "dummy"}


@pytest.mark.anyio
async def test_daily_recommend_service_fallback_returns_dummy() -> None:
    class _FakeScalarResult:
        @staticmethod
        def all() -> list:
            return []

    class _FakeResult:
        @staticmethod
        def scalars() -> _FakeScalarResult:
            return _FakeScalarResult()

    class _FakeSession:
        @staticmethod
        async def execute(_stmt) -> _FakeResult:
            return _FakeResult()

    data = await DailyRecommendService.get_today_recommend_service(
        db=_FakeSession(),  # type: ignore[arg-type]
        today=date(2026, 4, 21),
    )
    assert data.is_dummy is True
    assert data.source == "dummy"
    assert data.title


def test_terminal_recommendation_today_unauthorized(test_client: TestClient) -> None:
    r = test_client.get(TERMINAL_RECOMMENDATION_TODAY)
    assert r.status_code == 401


def test_terminal_recommendation_today_priority_by_span(test_client: TestClient) -> None:
    admin_headers = {"Authorization": f"Bearer {_admin_login(test_client)}"}
    tokens = _login(test_client, f"pytest-rec-span-{uuid.uuid4()}")
    user_headers = _auth_headers(tokens["access_token"])
    today = date.today().isoformat()
    long_range_end = date(date.today().year + 1, date.today().month, date.today().day).isoformat()

    r1 = test_client.post(
        TERMINAL_ADMIN_RECOMMENDATION,
        headers=admin_headers,
        json={
            "title": "年度通用推荐",
            "author": "Ops",
            "summary": "跨度很大",
            "start_date": today,
            "end_date": long_range_end,
            "repeat_mode": 1,
            "status": 1,
            "sort_weight": 1,
        },
    )
    assert r1.status_code == 200, r1.text

    r2 = test_client.post(
        TERMINAL_ADMIN_RECOMMENDATION,
        headers=admin_headers,
        json={
            "title": "今日专属推荐",
            "author": "Ops",
            "summary": "跨度最小",
            "start_date": today,
            "end_date": today,
            "repeat_mode": 1,
            "status": 1,
            "sort_weight": 999,
        },
    )
    assert r2.status_code == 200, r2.text

    r_today = test_client.get(TERMINAL_RECOMMENDATION_TODAY, headers=user_headers)
    assert r_today.status_code == 200, r_today.text
    body = r_today.json()
    _assert_success_envelope(body)
    assert body["data"] is not None
    assert body["data"]["title"] == "今日专属推荐"


@pytest.mark.anyio
async def test_recommendation_service_repeat_mode_every_other_day() -> None:
    class _Row:
        def __init__(
            self,
            row_id: int,
            *,
            start_date_value: date,
            end_date_value: date,
            repeat_mode_value: int,
        ) -> None:
            self.id = row_id
            self.title = "R"
            self.author = "A"
            self.summary = "S"
            self.background_image_url = None
            self.source_id = None
            self.start_date = start_date_value
            self.end_date = end_date_value
            self.repeat_mode = repeat_mode_value
            self.status = 1
            self.sort_weight = 100
            self.is_deleted = 0

    class _ScalarResult:
        def __init__(self, row):
            self._row = row

        def first(self):
            return self._row

    class _ExecuteResult:
        def __init__(self, row):
            self._row = row

        def scalars(self):
            return _ScalarResult(self._row)

    class _FakeSession:
        def __init__(self, row):
            self._row = row

        async def execute(self, _stmt):
            return _ExecuteResult(self._row)

    start = date(2026, 4, 20)
    hit_day = date(2026, 4, 22)  # diff=2 命中
    miss_day = date(2026, 4, 21)  # diff=1 不命中
    row = _Row(1, start_date_value=start, end_date_value=date(2026, 4, 30), repeat_mode_value=2)

    hit_auth = SimpleNamespace(db=_FakeSession(row), check_data_scope=False)
    hit = await RecommendationClientService.get_today_service(auth=hit_auth, current_date=hit_day)
    assert hit is not None
    assert hit["id"] == 1
    assert hit["effect_date"] == hit_day.isoformat()

    miss_auth = SimpleNamespace(db=_FakeSession(None), check_data_scope=False)
    miss = await RecommendationClientService.get_today_service(auth=miss_auth, current_date=miss_day)
    assert miss is None


def test_terminal_controller_auth_boundary_guardrails() -> None:
    root = Path(__file__).resolve().parents[1]
    client_file = root / "app/api/v1/module_ym_app_admin/user_manage/terminal/client_controller.py"
    admin_file = root / "app/api/v1/module_ym_app_admin/user_manage/terminal/admin_controller.py"

    client_text = client_file.read_text(encoding="utf-8")
    admin_text = admin_file.read_text(encoding="utf-8")

    assert "AuthPermission(" not in client_text
    assert "get_current_terminal_user" in client_text
    assert "AuthPermission(" in admin_text
    assert "get_current_terminal_user" not in admin_text
