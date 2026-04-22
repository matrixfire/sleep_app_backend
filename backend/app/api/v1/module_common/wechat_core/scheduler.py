from apscheduler.triggers.interval import IntervalTrigger

from app.config.setting import settings
from app.core.logger import log

from .token_service import (
    refresh_wechat_mini_cgi_access_token,
    refresh_wechat_mini_cgi_access_token_if_configured,
    wechat_mini_cgi_token_configured,
)

CGI_TOKEN_JOB_ID = "builtin_wechat_mini_cgi_access_token"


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
        id=CGI_TOKEN_JOB_ID,
        name="微信小程序 CGI access_token 刷新",
        jobstore="default",
        replace_existing=True,
    )
    log.info(f"已注册 CGI access_token 定时任务，间隔 {interval}s")


__all__ = [
    "register_wechat_mini_cgi_token_scheduler",
    "refresh_wechat_mini_cgi_access_token_if_configured",
]
