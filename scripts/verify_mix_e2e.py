"""E2E verification script for terminal mix module (v0.2).

Usage:
    python scripts/verify_mix_e2e.py
    python scripts/verify_mix_e2e.py --base-url http://127.0.0.1:8001/api/v1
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
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: int = 20,
) -> requests.Response:
    print_block(f"{method.upper()} {url}")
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
        raise RuntimeError(f"{scene} failed, http={resp.status_code}")
    if isinstance(body, dict) and body.get("success") is False:
        raise RuntimeError(f"{scene} failed, msg={body.get('msg')}")
    if not isinstance(body, dict):
        raise RuntimeError(f"{scene} failed, non-json response")
    return body


def build_headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify terminal mix v0.2 full flow with pan field.")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8001/api/v1",
        help="API base URL, e.g. http://127.0.0.1:8001/api/v1",
    )
    parser.add_argument("--timeout", type=int, default=20, help="HTTP timeout seconds")
    parser.add_argument("--access-token", default=None, help="C端 access_token（可选）")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    timeout = args.timeout

    print_block("MIX V0.2 E2E START")
    print(f"Base URL: {base_url}")
    print(f"Start Time: {datetime.now().isoformat(timespec='seconds')}")

    access_token = (args.access_token or "").strip()
    if not access_token:
        access_token = input("请输入 C端 access_token：").strip()
    if not access_token:
        raise ValueError("access_token 不能为空")
    headers = build_headers(access_token)
    session = requests.Session()

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    create_payload = {
        "mix_name": f"E2E Mix {now_str}",
        "bg_image": "https://cdn.example.com/mix-v02-bg.png",
        "items": [
            {"sound_id": 101, "volume": 35, "pan": -60},
            {"sound_id": 202, "volume": 75, "pan": 40},
        ],
    }
    resp_create = call_api(
        session,
        "POST",
        f"{base_url}/terminal/mix",
        json_body=create_payload,
        headers=headers,
        timeout=timeout,
    )
    body_create = ensure_success(resp_create, "step1 create mix")
    data_create = body_create.get("data") or {}
    mix_id = int(data_create.get("id"))
    items = data_create.get("items") or []
    if len(items) != 2 or "pan" not in items[0]:
        raise RuntimeError("step1 create mix failed: pan field not persisted")
    print(f"[extract] mix_id={mix_id}")

    resp_list = call_api(
        session,
        "GET",
        f"{base_url}/terminal/mix/list",
        params={"page_no": 1, "page_size": 10},
        headers=headers,
        timeout=timeout,
    )
    body_list = ensure_success(resp_list, "step2 list mix")
    data_list = body_list.get("data") or {}
    for key in ("items", "total", "page_no", "page_size", "has_next"):
        if key not in data_list:
            raise RuntimeError(f"step2 list mix failed: missing pagination key {key}")
    if not any(int(item.get("id", 0)) == mix_id for item in data_list.get("items", [])):
        raise RuntimeError("step2 list mix failed: created mix not found")

    update_payload = {
        "mix_name": f"E2E Mix Updated {now_str}",
        "items": [
            {"sound_id": 303, "volume": 90, "pan": 100},
        ],
    }
    resp_update = call_api(
        session,
        "PATCH",
        f"{base_url}/terminal/mix/{mix_id}",
        json_body=update_payload,
        headers=headers,
        timeout=timeout,
    )
    body_update = ensure_success(resp_update, "step3 update mix")
    update_items = (body_update.get("data") or {}).get("items") or []
    if update_items != [{"sound_id": 303, "volume": 90, "pan": 100}]:
        raise RuntimeError("step3 update mix failed: updated pan/items mismatch")

    resp_delete = call_api(
        session,
        "DELETE",
        f"{base_url}/terminal/mix/{mix_id}",
        headers=headers,
        timeout=timeout,
    )
    ensure_success(resp_delete, "step4 delete mix")

    resp_detail = call_api(
        session,
        "GET",
        f"{base_url}/terminal/mix/{mix_id}",
        headers=headers,
        timeout=timeout,
    )
    if resp_detail.status_code < 400:
        raise RuntimeError("step5 verify delete failed: deleted mix still accessible")

    print_block("MIX V0.2 E2E PASSED")
    print("Create(with pan) -> List(pagination) -> Update -> Delete full chain passed.")
    print(f"Finish Time: {datetime.now().isoformat(timespec='seconds')}")


if __name__ == "__main__":
    main()
