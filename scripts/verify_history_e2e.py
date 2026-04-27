"""E2E verification script for V0.2 history module.

Flow:
1) Login
2) Trigger browse same resource multiple times (dedupe scenario)
3) Trigger play on same resource (refresh last action/time)
4) Query /terminal/history/list and verify single row + latest refresh
5) Delete this resource history and verify gone

Usage:
    python scripts/verify_history_e2e.py
    python scripts/verify_history_e2e.py --base-url http://127.0.0.1:8001/api/v1
"""

from __future__ import annotations

import argparse
import json
import time
import uuid
from datetime import datetime
from typing import Any

import requests


SEPARATOR = "=" * 90


def pretty_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def safe_json(resp: requests.Response) -> Any:
    try:
        return resp.json()
    except Exception:
        return {"_non_json_response_text": resp.text}


def print_block(title: str) -> None:
    print(f"\n{SEPARATOR}")
    print(title)
    print(SEPARATOR)


def call_api(
    session: requests.Session,
    role: str,
    method: str,
    url: str,
    *,
    json_body: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 20,
) -> requests.Response:
    print_block(f"{role} REQUEST  {method.upper()}  {url}")
    print(f"Role: {role}")
    print(f"Method: {method.upper()}")
    print(f"URL: {url}")
    print(f"Headers: {pretty_json(headers or {})}")
    print(f"JSON Body: {pretty_json(json_body) if json_body is not None else 'None'}")
    resp = session.request(
        method=method.upper(),
        url=url,
        json=json_body,
        headers=headers,
        timeout=timeout,
    )
    body = safe_json(resp)
    print(f"\nHTTP Status: {resp.status_code}")
    print("Response JSON:")
    print(pretty_json(body))
    print(SEPARATOR)
    return resp


def ensure_success(resp: requests.Response, scene: str) -> dict[str, Any]:
    body = safe_json(resp)
    if resp.status_code >= 400:
        raise RuntimeError(f"{scene} 失败，HTTP {resp.status_code}")
    if isinstance(body, dict) and body.get("success") is False:
        raise RuntimeError(f"{scene} 失败，业务 success=false，msg={body.get('msg')}")
    return body if isinstance(body, dict) else {}


def extract_access_token(body: dict[str, Any]) -> str:
    data = body.get("data")
    if not isinstance(data, dict):
        raise RuntimeError("登录响应 data 结构异常")
    token = data.get("access_token")
    if not token:
        raise RuntimeError("登录响应缺少 access_token")
    return str(token)


def build_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def find_target_item(items: list[dict[str, Any]], *, resource_type: str, resource_id: str) -> dict[str, Any] | None:
    for item in items:
        if (
            str(item.get("resource_type", "")).upper() == resource_type.upper()
            and str(item.get("resource_id", "")) == resource_id
        ):
            return item
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify V0.2 history list dedupe/refresh/delete.")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8001/api/v1",
        help="API base URL",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=20,
        help="HTTP timeout seconds",
    )
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    timeout = args.timeout

    print_block("HISTORY E2E START")
    print(f"Base URL: {base_url}")
    print(f"Start Time: {datetime.now().isoformat(timespec='seconds')}")

    session = requests.Session()
    resource_id = str(int(uuid.uuid4().int % 1_000_000) + 1)
    resource_type = "SOUND"

    # 1) Login
    login_resp = call_api(
        session,
        "C端",
        "POST",
        f"{base_url}/terminal/auth/wechat/login",
        json_body={"code": f"e2e-history-{uuid.uuid4()}"},
        timeout=timeout,
    )
    login_body = ensure_success(login_resp, "步骤1 登录")
    access_token = extract_access_token(login_body)
    headers = build_headers(access_token)
    print(f"[提取] access_token(prefix)={access_token[:24]}...")

    # 2) 连续浏览同一资源（同 ID）
    browse_payload_1 = {
        "sound_id": int(resource_id),
        "resource_type": resource_type,
        "resource_id": resource_id,
        "resource_title": "History First Title",
        "resource_cover_url": "https://cdn.example.com/history-first.png",
        "category_code": "scene",
    }
    ensure_success(
        call_api(
            session,
            "C端",
            "POST",
            f"{base_url}/terminal/behavior/browse",
            headers=headers,
            json_body=browse_payload_1,
            timeout=timeout,
        ),
        "步骤2-1 浏览上报",
    )
    time.sleep(1)
    browse_payload_2 = {
        "sound_id": int(resource_id),
        "resource_type": resource_type,
        "resource_id": resource_id,
        "resource_title": "History Second Title",
        "resource_cover_url": "https://cdn.example.com/history-second.png",
        "category_code": "scene",
    }
    ensure_success(
        call_api(
            session,
            "C端",
            "POST",
            f"{base_url}/terminal/behavior/browse",
            headers=headers,
            json_body=browse_payload_2,
            timeout=timeout,
        ),
        "步骤2-2 浏览上报（同资源）",
    )
    time.sleep(1)

    # 3) 播放同一资源，确保最后行为刷新为 PLAY
    play_payload = {
        "sound_id": int(resource_id),
        "progress": 123,
        "duration": 456,
        "resource_type": resource_type,
        "resource_id": resource_id,
        "resource_title": "History Play Title",
        "resource_cover_url": "https://cdn.example.com/history-play.png",
        "category_code": "scene",
    }
    ensure_success(
        call_api(
            session,
            "C端",
            "POST",
            f"{base_url}/terminal/behavior/play",
            headers=headers,
            json_body=play_payload,
            timeout=timeout,
        ),
        "步骤3 播放上报",
    )

    # 4) 查询历史并验证去重 + 最后时间刷新
    list_resp = call_api(
        session,
        "C端",
        "GET",
        f"{base_url}/terminal/history/list?page_no=1&page_size=50&resource_type={resource_type}",
        headers=headers,
        timeout=timeout,
    )
    list_body = ensure_success(list_resp, "步骤4 查询历史列表")
    items = list_body.get("data", {}).get("items", [])
    matched_items = [
        item
        for item in items
        if str(item.get("resource_type", "")).upper() == resource_type
        and str(item.get("resource_id", "")) == resource_id
    ]
    if len(matched_items) != 1:
        raise RuntimeError(f"去重校验失败：期望同资源仅1条，实际={len(matched_items)}")
    target = matched_items[0]
    if target.get("last_action_type") != "PLAY":
        raise RuntimeError(
            f"最后行为刷新校验失败：期望 last_action_type=PLAY，实际={target.get('last_action_type')}"
        )
    print("[校验] 同一资源多次浏览后列表仍为单条，且最后行为已刷新为 PLAY。")
    print("[目标记录]")
    print(pretty_json(target))

    # 5) 删除该资源历史并校验消失
    ensure_success(
        call_api(
            session,
            "C端",
            "DELETE",
            f"{base_url}/terminal/history?resource_type={resource_type}&resource_id={resource_id}",
            headers=headers,
            timeout=timeout,
        ),
        "步骤5 删除资源历史",
    )
    list_after_resp = call_api(
        session,
        "C端",
        "GET",
        f"{base_url}/terminal/history/list?page_no=1&page_size=50&resource_type={resource_type}",
        headers=headers,
        timeout=timeout,
    )
    list_after_body = ensure_success(list_after_resp, "步骤5-2 删除后查询")
    items_after = list_after_body.get("data", {}).get("items", [])
    if find_target_item(items_after, resource_type=resource_type, resource_id=resource_id):
        raise RuntimeError("删除校验失败：目标资源仍存在于历史列表")
    print("[校验] 删除后目标资源已从历史列表移除。")

    print_block("HISTORY E2E FINISHED")
    print(f"End Time: {datetime.now().isoformat(timespec='seconds')}")


if __name__ == "__main__":
    main()

