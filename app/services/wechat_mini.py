from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode
from urllib.request import urlopen

from fastapi import HTTPException, status

from app.core.config import settings


@dataclass(frozen=True)
class WeChatSession:
    openid: str
    session_key: str | None = None
    unionid: str | None = None


def exchange_code_for_session(code: str) -> WeChatSession:
    """
    Exchange mini-program login code for openid using WeChat jscode2session.
    https://developers.weixin.qq.com/miniprogram/en/dev/OpenApiDoc/user-login/code2Session.html
    """
    if not code:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="code is required")
    if not settings.WECHAT_MINI_APPID or not settings.WECHAT_MINI_SECRET:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="WeChat mini-program credentials not configured",
        )

    query = urlencode(
        {
            "appid": settings.WECHAT_MINI_APPID,
            "secret": settings.WECHAT_MINI_SECRET,
            "js_code": code,
            "grant_type": "authorization_code",
        }
    )
    url = f"https://api.weixin.qq.com/sns/jscode2session?{query}"

    try:
        with urlopen(url, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
        data: dict[str, Any] = json.loads(raw)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to reach WeChat server",
        )

    # WeChat returns errcode/errmsg on failure
    if "errcode" in data and data.get("errcode"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"WeChat login failed: {data.get('errmsg', 'unknown error')}",
        )

    openid = data.get("openid")
    if not openid:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="WeChat response missing openid",
        )

    return WeChatSession(
        openid=str(openid),
        session_key=data.get("session_key"),
        unionid=data.get("unionid"),
    )

