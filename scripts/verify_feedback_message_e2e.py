"""E2E verification script for feedback/message cross-module interaction.

Usage:
    python scripts/verify_feedback_message_e2e.py
    python scripts/verify_feedback_message_e2e.py --base-url http://127.0.0.1:8001/api/v1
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


def require_data_field(body: Any, field: str, scene: str) -> Any:
    if not isinstance(body, dict):
        raise RuntimeError(f"{scene} 响应不是 JSON 对象")
    data = body.get("data")
    if not isinstance(data, dict):
        raise RuntimeError(f"{scene} 响应中 data 结构异常")
    value = data.get(field)
    if value in (None, ""):
        raise RuntimeError(f"{scene} 响应缺少必需字段: data.{field}")
    return value


def ensure_success(resp: requests.Response, scene: str) -> dict[str, Any]:
    body = safe_json(resp)
    if resp.status_code >= 400:
        raise RuntimeError(f"{scene} 失败，HTTP {resp.status_code}")
    if isinstance(body, dict) and body.get("success") is False:
        raise RuntimeError(f"{scene} 失败，业务 success=false，msg={body.get('msg')}")
    return body if isinstance(body, dict) else {}


def extract_feedback_from_list(body: dict[str, Any], feedback_id: int) -> dict[str, Any]:
    data = body.get("data")
    if not isinstance(data, dict):
        raise RuntimeError("B端留言列表响应 data 结构异常")
    items = data.get("items")
    if not isinstance(items, list):
        raise RuntimeError("B端留言列表响应中 data.items 结构异常")
    for item in items:
        if isinstance(item, dict) and int(item.get("id", -1)) == feedback_id:
            return item
    raise RuntimeError(f"未在 B端留言列表中找到 feedback_id={feedback_id}")


def extract_feedback_reply_message_id(body: dict[str, Any]) -> int:
    data = body.get("data")
    if not isinstance(data, dict):
        raise RuntimeError("C端消息列表响应 data 结构异常")
    items = data.get("items")
    if not isinstance(items, list):
        raise RuntimeError("C端消息列表响应中 data.items 结构异常")

    for item in items:
        if not isinstance(item, dict):
            continue
        if (item.get("message_type") or "").upper() == "FEEDBACK_REPLY":
            message_id = item.get("id")
            if not isinstance(message_id, int):
                raise RuntimeError("命中的 FEEDBACK_REPLY 消息缺少有效 id")
            return message_id
    raise RuntimeError("未在 C端消息列表中找到 message_type=FEEDBACK_REPLY 的消息")


def build_headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verify C/B interaction chain between feedback_manage and message_manage."
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8001/api/v1",
        help="API base URL, e.g. http://127.0.0.1:8001/api/v1",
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

    print_block("FEEDBACK + MESSAGE E2E START")
    print(f"Base URL: {base_url}")
    print(f"Start Time: {datetime.now().isoformat(timespec='seconds')}")

    c_token = input("请输入 C端(终端用户) access_token：").strip()
    if not c_token:
        raise ValueError("C端 access_token 不能为空")
    b_token = input("请输入 B端(运营管理员) admin_token：").strip()
    if not b_token:
        raise ValueError("B端 admin_token 不能为空")

    c_headers = build_headers(c_token)
    b_headers = build_headers(b_token)

    session = requests.Session()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Action 1: C端提交留言
    create_payload = {
        "content": f"E2E留言验证 {now_str}",
        "feedback_type": "BUG",
        "app_source_path": "睡眠>森林详情页",
        "device_info": "iPhone 11 iOS12.2",
        "image_url": "https://example.com/e2e-feedback.png",
    }
    resp_create = call_api(
        session,
        "C端",
        "POST",
        f"{base_url}/terminal/feedback",
        json_body=create_payload,
        headers=c_headers,
        timeout=timeout,
    )
    body_create = ensure_success(resp_create, "动作1 C端提交留言")
    feedback_id = int(require_data_field(body_create, "id", "动作1 C端提交留言"))
    print(f"[提取] feedback_id = {feedback_id}")

    # Action 2: B端查看留言列表并查出该留言
    resp_list = call_api(
        session,
        "B端",
        "GET",
        f"{base_url}/terminal/admin/feedback/list",
        headers=b_headers,
        timeout=timeout,
    )
    body_list = ensure_success(resp_list, "动作2 B端查看留言列表")
    matched_feedback = extract_feedback_from_list(body_list, feedback_id)
    print("[校验] 在 B端留言列表中命中目标留言：")
    print(pretty_json(matched_feedback))

    # Action 3: B端回复留言
    reply_payload = {
        "reply_content": f"E2E回复验证：您的反馈已处理，时间 {now_str}",
    }
    resp_reply = call_api(
        session,
        "B端",
        "POST",
        f"{base_url}/terminal/admin/feedback/{feedback_id}/reply",
        json_body=reply_payload,
        headers=b_headers,
        timeout=timeout,
    )
    body_reply = ensure_success(resp_reply, "动作3 B端回复留言")
    reply_status = require_data_field(body_reply, "feedback_status", "动作3 B端回复留言")
    if str(reply_status).upper() != "REPLIED":
        raise RuntimeError(f"动作3 状态异常，期望 REPLIED，实际={reply_status}")
    print("[校验] 留言状态已更新为 REPLIED")

    # Action 4: C端消息列表查收 FEEDBACK_REPLY 并提取 message_id
    resp_msg_list = call_api(
        session,
        "C端",
        "GET",
        f"{base_url}/terminal/message/list",
        headers=c_headers,
        timeout=timeout,
    )
    body_msg_list = ensure_success(resp_msg_list, "动作4 C端查收消息列表")
    message_id = extract_feedback_reply_message_id(body_msg_list)
    print(f"[提取] message_id = {message_id}")

    # Action 5: C端将消息标记已读
    resp_msg_read = call_api(
        session,
        "C端",
        "POST",
        f"{base_url}/terminal/message/{message_id}/read",
        headers=c_headers,
        timeout=timeout,
    )
    ensure_success(resp_msg_read, "动作5 C端已读消息")
    print("[校验] FEEDBACK_REPLY 消息已成功标记为已读")

    print_block("FEEDBACK + MESSAGE E2E FINISHED")
    print(f"End Time: {datetime.now().isoformat(timespec='seconds')}")
    print(f"Final Feedback ID: {feedback_id}")
    print(f"Final Message ID: {message_id}")


if __name__ == "__main__":
    main()
