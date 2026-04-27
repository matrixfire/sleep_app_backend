"""E2E verification script for favorite flow based on V0.2 favorite APIs.

Flow:
1) Login (wechat mock code exchange)
2) Favorite one resource (sound)
3) Query favorite list
4) Cancel favorite
5) Query favorite list again

Usage:
    python scripts/verify_favorite_e2e.py
    python scripts/verify_favorite_e2e.py --base-url http://127.0.0.1:8001/api/v1 --sound-id 1001
"""

from __future__ import annotations

import argparse
import json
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
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def list_contains_resource(body: dict[str, Any], resource_type: str, resource_id: str) -> bool:
    data = body.get("data")
    if not isinstance(data, dict):
        return False
    items = data.get("items")
    if not isinstance(items, list):
        return False
    return any(
        isinstance(item, dict)
        and str(item.get("resource_type", "")).upper() == resource_type.upper()
        and str(item.get("resource_id", "")) == resource_id
        for item in items
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify favorite/cancel/list flow.")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8001/api/v1",
        help="API base URL, e.g. http://127.0.0.1:8001/api/v1",
    )
    parser.add_argument(
        "--resource-type",
        default="SOUND",
        help="Resource type, e.g. SOUND",
    )
    parser.add_argument(
        "--resource-id",
        default="1001",
        help="Resource id used for favorite flow",
    )
    parser.add_argument(
        "--resource-title",
        default="E2E Sleep Sound",
        help="Snapshot title",
    )
    parser.add_argument(
        "--resource-cover-url",
        default="https://example.com/e2e-sound-cover.png",
        help="Snapshot cover URL",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=20,
        help="HTTP timeout seconds",
    )
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    resource_type = args.resource_type.upper()
    resource_id = args.resource_id
    resource_title = args.resource_title
    resource_cover_url = args.resource_cover_url
    timeout = args.timeout

    print_block("FAVORITE E2E START")
    print(f"Base URL: {base_url}")
    print(f"Resource Type: {resource_type}")
    print(f"Resource ID: {resource_id}")
    print(f"Start Time: {datetime.now().isoformat(timespec='seconds')}")

    session = requests.Session()

    # 1) Login
    login_code = f"e2e-favorite-{uuid.uuid4()}"
    resp_login = call_api(
        session,
        "C端",
        "POST",
        f"{base_url}/terminal/auth/wechat/login",
        json_body={"code": login_code},
        timeout=timeout,
    )
    body_login = ensure_success(resp_login, "步骤1 登录")
    access_token = extract_access_token(body_login)
    c_headers = build_headers(access_token)
    print(f"[提取] access_token(prefix)={access_token[:24]}...")

    # 2) Favorite resource
    resp_fav = call_api(
        session,
        "C端",
        "POST",
        f"{base_url}/terminal/favorite",
        headers=c_headers,
        json_body={
            "resource_type": resource_type,
            "resource_id": resource_id,
            "resource_title": resource_title,
            "resource_cover_url": resource_cover_url,
        },
        timeout=timeout,
    )
    ensure_success(resp_fav, "步骤2 收藏资源")

    # 3) Favorite list should contain resource
    resp_list_1 = call_api(
        session,
        "C端",
        "GET",
        f"{base_url}/terminal/favorite/list?page_no=1&page_size=50&resource_type={resource_type}",
        headers=c_headers,
        timeout=timeout,
    )
    body_list_1 = ensure_success(resp_list_1, "步骤3 查看收藏列表")
    if not list_contains_resource(body_list_1, resource_type, resource_id):
        raise RuntimeError(f"步骤3 校验失败：收藏列表未包含 {resource_type}:{resource_id}")
    print(f"[校验] 收藏列表已包含 {resource_type}:{resource_id}")

    # 4) Cancel favorite
    resp_cancel = call_api(
        session,
        "C端",
        "DELETE",
        f"{base_url}/terminal/favorite?resource_type={resource_type}&resource_id={resource_id}",
        headers=c_headers,
        timeout=timeout,
    )
    ensure_success(resp_cancel, "步骤4 取消收藏")

    # 5) Favorite list should NOT contain resource
    resp_list_2 = call_api(
        session,
        "C端",
        "GET",
        f"{base_url}/terminal/favorite/list?page_no=1&page_size=50&resource_type={resource_type}",
        headers=c_headers,
        timeout=timeout,
    )
    body_list_2 = ensure_success(resp_list_2, "步骤5 再次查看收藏列表")
    if list_contains_resource(body_list_2, resource_type, resource_id):
        raise RuntimeError(f"步骤5 校验失败：取消后收藏列表仍包含 {resource_type}:{resource_id}")
    print(f"[校验] 取消收藏后列表已移除 {resource_type}:{resource_id}")

    print_block("FAVORITE E2E FINISHED")
    print(f"End Time: {datetime.now().isoformat(timespec='seconds')}")


if __name__ == "__main__":
    main()

