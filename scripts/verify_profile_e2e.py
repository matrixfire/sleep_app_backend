"""E2E verification script for terminal profile/preference APIs.

Usage:
    python scripts/verify_profile_e2e.py
    python scripts/verify_profile_e2e.py --base-url http://127.0.0.1:8001/api/v1 --phone 17727962501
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
    method: str,
    url: str,
    *,
    json_body: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 20,
) -> requests.Response:
    print_block(f"REQUEST  {method.upper()}  {url}")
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


def require_access_token(resp: requests.Response) -> str:
    data = safe_json(resp)
    token = (
        data.get("data", {}).get("access_token")
        if isinstance(data, dict)
        else None
    )
    if not token:
        raise RuntimeError("未从登录响应中提取到 access_token，请检查登录响应。")
    return token


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verify terminal profile/preference APIs from pure client perspective."
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8001/api/v1",
        help="API base URL, e.g. http://127.0.0.1:8001/api/v1",
    )
    parser.add_argument(
        "--phone",
        default="17727962501",
        help="Test phone number used for SMS login flow",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=20,
        help="HTTP timeout seconds",
    )
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    phone = args.phone
    timeout = args.timeout

    print_block("PROFILE/PREFERENCE E2E START")
    print(f"Base URL: {base_url}")
    print(f"Test Phone: {phone}")
    print(f"Start Time: {datetime.now().isoformat(timespec='seconds')}")

    session = requests.Session()

    # Step 1: send phone code
    send_code_resp = call_api(
        session,
        "POST",
        f"{base_url}/terminal/auth/phone/code/send",
        json_body={"phone": phone, "scene": "app_login"},
        timeout=timeout,
    )

    if send_code_resp.status_code >= 400:
        raise RuntimeError("验证码发送失败，请先排查服务状态或请求参数。")

    # Step 2: manual input code from backend console
    verify_code = input("\n请输入你在控制台看到的 4 位验证码：").strip()
    if len(verify_code) != 4 or not verify_code.isdigit():
        raise ValueError("验证码格式错误：必须为 4 位数字。")

    # Step 3: phone login and extract token
    login_resp = call_api(
        session,
        "POST",
        f"{base_url}/terminal/auth/phone/login",
        json_body={"phone": phone, "code": verify_code, "scene": "app_login"},
        timeout=timeout,
    )
    if login_resp.status_code >= 400:
        raise RuntimeError("手机号登录失败，请检查验证码或查看响应详情。")

    access_token = require_access_token(login_resp)
    auth_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    print_block("TOKEN EXTRACTED")
    print(f"access_token (prefix): {access_token[:24]}...")

    # Step 4: profile & preference core chain
    call_api(
        session,
        "GET",
        f"{base_url}/terminal/profile/me",
        headers=auth_headers,
        timeout=timeout,
    )

    call_api(
        session,
        "PATCH",
        f"{base_url}/terminal/profile/me",
        headers=auth_headers,
        json_body={
            "nickname": "E2E_用户",
            "gender": "1",
            "avatar_url": "https://example.com/e2e-avatar.png",
        },
        timeout=timeout,
    )

    call_api(
        session,
        "GET",
        f"{base_url}/terminal/profile/preference",
        headers=auth_headers,
        timeout=timeout,
    )

    call_api(
        session,
        "PATCH",
        f"{base_url}/terminal/profile/preference",
        headers=auth_headers,
        json_body={
            "is_sleep_on": 1,
            "is_nap_on": 1,
            "is_focus_on": 1,
            "sleep_volume": 65,
            "nap_volume": 55,
            "focus_duration": 30,
            "breath_duration": 10,
            "is_mix_play_on": 1,
        },
        timeout=timeout,
    )

    call_api(
        session,
        "GET",
        f"{base_url}/terminal/profile/dashboard",
        headers=auth_headers,
        timeout=timeout,
    )

    print_block("PROFILE/PREFERENCE E2E FINISHED")
    print(f"End Time: {datetime.now().isoformat(timespec='seconds')}")


if __name__ == "__main__":
    main()
