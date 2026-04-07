"""
微信开放平台：小程序 code2session。

生产环境将 WECHAT_MINI_MOCK_ENABLE=false 并配置 WECHAT_MINI_APP_ID / SECRET。
"""

import hashlib
from typing import Any

import httpx

from app.config.setting import settings
from app.core.exceptions import CustomException
from app.core.logger import log


WECHAT_CODE2SESSION_URL = "https://api.weixin.qq.com/sns/jscode2session"


async def exchange_code_for_openid(js_code: str) -> tuple[str, str | None, str | None]:
    """
    使用 wx.login 得到的 code 换取 openid。

    返回:
        openid, session_key, unionid
    """
    if settings.WECHAT_MINI_MOCK_ENABLE:
        raw = f"{js_code}:{settings.WECHAT_MINI_APP_ID or 'mock_app'}"
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:28]
        openid = f"mock_{digest}"
        log.info("微信小程序 code2session 使用 MOCK，openid={}", openid)
        return openid, "mock_session_key", None

    if not settings.WECHAT_MINI_APP_ID or not settings.WECHAT_MINI_APP_SECRET:
        raise CustomException(
            msg="未配置微信小程序 AppId/Secret，请关闭 MOCK 后在环境配置 WECHAT_MINI_APP_ID 与 WECHAT_MINI_APP_SECRET",
        )

    params = {
        "appid": settings.WECHAT_MINI_APP_ID,
        "secret": settings.WECHAT_MINI_APP_SECRET,
        "js_code": js_code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.get(WECHAT_CODE2SESSION_URL, params=params)
        r.raise_for_status()
        data: dict[str, Any] = r.json()

    if data.get("errcode"):
        log.error("微信 code2session 失败: {}", data)
        raise CustomException(
            msg=f"微信登录失败: {data.get('errmsg', 'unknown')}",
        )

    openid = data.get("openid")
    if not openid:
        raise CustomException(msg="微信未返回 openid")

    return openid, data.get("session_key"), data.get("unionid")
