"""E2E verification script for admin user dashboard and ban/unban flow.

Usage:
    python scripts/verify_admin_user_dashboard_e2e.py
    python scripts/verify_admin_user_dashboard_e2e.py --base-url http://127.0.0.1:8001/api/v1
"""

from __future__ import annotations

import argparse
import json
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
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 20,
) -> requests.Response:
    print_block(f"{role} REQUEST  {method.upper()}  {url}")
    print(f"Role: {role}")
    print(f"Method: {method.upper()}")
    print(f"URL: {url}")
    print(f"Headers: {pretty_json(headers or {})}")
    print(f"Query Params: {pretty_json(params) if params else 'None'}")
    print(f"JSON Body: {pretty_json(json_body) if json_body is not None else 'None'}")

    resp = session.request(
        method=method.upper(),
        url=url,
        json=json_body,
        params=params,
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
    if not isinstance(body, dict):
        raise RuntimeError(f"{scene} 响应非 JSON 对象")
    return body


def build_headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def require_id_from_list(body: dict[str, Any], phone_keyword: str) -> int:
    data = body.get("data") or {}
    items = data.get("items") or []
    for item in items:
        if not isinstance(item, dict):
            continue
        if phone_keyword in str(item.get("phone") or ""):
            return int(item["id"])
    raise RuntimeError("未在用户列表中命中目标用户")


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify admin user dashboard and ban/unban flow.")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8001/api/v1",
        help="API base URL, e.g. http://127.0.0.1:8001/api/v1",
    )
    parser.add_argument("--timeout", type=int, default=20, help="HTTP timeout seconds")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    timeout = args.timeout

    print_block("ADMIN USER DASHBOARD E2E START")
    print(f"Base URL: {base_url}")
    print(f"Start Time: {datetime.now().isoformat(timespec='seconds')}")

    admin_token = input("请输入 B端(运营管理员) admin_token：").strip()
    if not admin_token:
        raise ValueError("admin_token 不能为空")
    user_token = input("请输入 C端(终端用户) access_token：").strip()
    if not user_token:
        raise ValueError("access_token 不能为空")

    admin_headers = build_headers(admin_token)
    user_headers = build_headers(user_token)
    session = requests.Session()

    # 1) C端读取自身信息，获取 user_id
    resp_me = call_api(
        session,
        "C端",
        "GET",
        f"{base_url}/terminal/profile/me",
        headers=user_headers,
        timeout=timeout,
    )
    body_me = ensure_success(resp_me, "步骤1 C端读取自身信息")
    user_id = int((body_me.get("data") or {}).get("id"))
    user_phone = str((body_me.get("data") or {}).get("phone") or "")
    print(f"[提取] user_id={user_id}, phone={user_phone}")

    # 2) B端列表复合检索
    params = {"page_no": 1, "page_size": 20}
    if user_phone:
        params["phone"] = user_phone
    resp_list = call_api(
        session,
        "B端",
        "GET",
        f"{base_url}/terminal/admin/user/list",
        params=params,
        headers=admin_headers,
        timeout=timeout,
    )
    body_list = ensure_success(resp_list, "步骤2 B端用户列表检索")
    if user_phone:
        list_user_id = require_id_from_list(body_list, user_phone)
        print(f"[校验] 列表命中用户 id={list_user_id}")

    # 3) B端用户详情
    resp_detail = call_api(
        session,
        "B端",
        "GET",
        f"{base_url}/terminal/admin/user/detail/{user_id}",
        headers=admin_headers,
        timeout=timeout,
    )
    body_detail = ensure_success(resp_detail, "步骤3 B端用户详情")
    basic_info = (body_detail.get("data") or {}).get("basic_info") or {}
    print("[校验] 用户详情 basic_info：")
    print(pretty_json(basic_info))

    # 4) B端Dashboard
    resp_dashboard = call_api(
        session,
        "B端",
        "GET",
        f"{base_url}/terminal/admin/user/{user_id}/dashboard",
        headers=admin_headers,
        timeout=timeout,
    )
    body_dashboard = ensure_success(resp_dashboard, "步骤4 B端Dashboard")
    dashboard_data = body_dashboard.get("data") or {}
    required_blocks = ("overview", "engagement_summary", "interaction_summary", "recent_activity")
    for block in required_blocks:
        if block not in dashboard_data:
            raise RuntimeError(f"Dashboard 缺少关键区块: {block}")
    print("[校验] Dashboard 关键区块齐全")

    # 5) 封禁
    resp_ban = call_api(
        session,
        "B端",
        "POST",
        f"{base_url}/terminal/admin/user/{user_id}/ban",
        json_body={"operator_remark": "E2E ban check", "ban_reason": "E2E validation"},
        headers=admin_headers,
        timeout=timeout,
    )
    body_ban = ensure_success(resp_ban, "步骤5 B端封禁")
    if (body_ban.get("data") or {}).get("to_status") != "1":
        raise RuntimeError("封禁后状态不是 1")
    print("[校验] 封禁后状态 to_status=1")

    # 6) 解封
    resp_unban = call_api(
        session,
        "B端",
        "POST",
        f"{base_url}/terminal/admin/user/{user_id}/unban",
        json_body={"operator_remark": "E2E unban check"},
        headers=admin_headers,
        timeout=timeout,
    )
    body_unban = ensure_success(resp_unban, "步骤6 B端解封")
    if (body_unban.get("data") or {}).get("to_status") != "0":
        raise RuntimeError("解封后状态不是 0")
    print("[校验] 解封后状态 to_status=0")

    print_block("ADMIN USER DASHBOARD E2E PASSED")
    print("全链路验证通过：列表 -> 详情 -> dashboard -> ban -> unban")
    print(f"Finish Time: {datetime.now().isoformat(timespec='seconds')}")


if __name__ == "__main__":
    main()
