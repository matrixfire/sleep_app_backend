"""
微信小程序「服务端」access_token（client_credential），与 jscode2session 不同。

文档: https://developers.weixin.qq.com/miniprogram/dev/OpenApiDoc/mp-access-token/getAccessToken.html

凭证来自环境变量 WECHAT_MINI_APP_ID / WECHAT_MINI_APP_SECRET；缓存键见 RedisInitKeyConfig.WECHAT_MINI_CGI_ACCESS_TOKEN。
"""

from __future__ import annotations

from typing import Any

import httpx
from apscheduler.triggers.interval import IntervalTrigger
from redis.asyncio.client import Redis

from app.common.enums import RedisInitKeyConfig
from app.config.setting import settings
from app.core.exceptions import CustomException
from app.core.logger import log
from app.core.redis_crud import RedisCURD

WECHAT_CGI_ACCESS_TOKEN_URL = "https://api.weixin.qq.com/cgi-bin/token"
_CGI_TOKEN_JOB_ID = "builtin_wechat_mini_cgi_access_token"
# Redis 过期比微信 expires_in 略短，避免边界上使用已失效 token
_CGI_TOKEN_TTL_BUFFER_SECONDS = 300


def wechat_mini_cgi_token_configured() -> bool:
    return bool(
        settings.WECHAT_MINI_APP_ID.strip() and settings.WECHAT_MINI_APP_SECRET.strip()
    )


async def refresh_wechat_mini_cgi_access_token(redis: Redis) -> str | None:
    """
    请求微信接口刷新 CGI access_token，并写入 Redis。

    返回: token 字符串；失败返回 None（不抛异常，供定时任务与预热使用）。
    """
    if not wechat_mini_cgi_token_configured():
        log.warning("未配置 WECHAT_MINI_APP_ID / WECHAT_MINI_APP_SECRET，跳过 CGI access_token 刷新")
        return None

    params = {
        "grant_type": "client_credential",
        "appid": settings.WECHAT_MINI_APP_ID.strip(),
        "secret": settings.WECHAT_MINI_APP_SECRET.strip(),
    }
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            r = await client.get(WECHAT_CGI_ACCESS_TOKEN_URL, params=params)
            r.raise_for_status()
            data: dict[str, Any] = r.json()
    except Exception as e:
        log.error(f"请求微信 CGI access_token 网络异常: {e!s}")
        return None

    if data.get("errcode"):
        log.error(f"微信 CGI access_token 接口错误: {data}")
        return None

    token = data.get("access_token")
    if not token:
        log.error(f"微信 CGI access_token 响应缺少 access_token: {data}")
        return None

    expires_in = int(data.get("expires_in") or 7200)
    ttl = max(expires_in - _CGI_TOKEN_TTL_BUFFER_SECONDS, 60)

    redis_key = RedisInitKeyConfig.WECHAT_MINI_CGI_ACCESS_TOKEN.key
    ok = await RedisCURD(redis).set(key=redis_key, value=token, expire=ttl)
    if not ok:
        log.error("写入 Redis CGI access_token 失败")
        return None

    log.info(f"微信 CGI access_token 已刷新并缓存，TTL≈{ttl}s")
    return str(token)


async def refresh_wechat_mini_cgi_access_token_if_configured(redis: Redis | None) -> None:
    """应用启动时预热；失败只打日志，不中断启动。"""
    if not redis or not wechat_mini_cgi_token_configured():
        return
    await refresh_wechat_mini_cgi_access_token(redis)


async def get_wechat_mini_cgi_access_token(redis: Redis) -> str:
    """
    供业务调用微信服务端 API（模板消息等）：优先读缓存，缺失则强制刷新一次。
    """
    redis_key = RedisInitKeyConfig.WECHAT_MINI_CGI_ACCESS_TOKEN.key
    cached = await RedisCURD(redis).get(redis_key)
    if cached:
        return str(cached)

    token = await refresh_wechat_mini_cgi_access_token(redis)
    if not token:
        raise CustomException(msg="微信小程序服务端 access_token 不可用，请检查凭证与网络")
    return token


async def _scheduled_refresh_wechat_mini_cgi_access_token() -> None:
    from app.core.ap_scheduler import SchedulerUtil

    rd = SchedulerUtil.redis_instance
    if not rd:
        log.warning("调度任务：Redis 未就绪，跳过 CGI access_token 刷新")
        return
    await refresh_wechat_mini_cgi_access_token(rd)


def register_wechat_mini_cgi_token_scheduler() -> None:
    """在 init_scheduler 之后调用；未配置 AppId/Secret 时不注册。"""
    if not wechat_mini_cgi_token_configured():
        log.info("未配置微信小程序 AppId/Secret，不注册 CGI access_token 定时任务")
        return

    from app.core.ap_scheduler import scheduler

    interval = max(int(settings.WECHAT_MINI_CGI_TOKEN_REFRESH_SECONDS), 300)
    scheduler.add_job(
        _scheduled_refresh_wechat_mini_cgi_access_token,
        IntervalTrigger(seconds=interval),
        id=_CGI_TOKEN_JOB_ID,
        name="微信小程序 CGI access_token 刷新",
        jobstore="default",
        replace_existing=True,
    )
    log.info(f"已注册 CGI access_token 定时任务，间隔 {interval}s")
