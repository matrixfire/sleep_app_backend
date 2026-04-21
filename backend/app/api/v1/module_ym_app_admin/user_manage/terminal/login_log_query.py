"""终端用户最近一条登录日志查询（用于运营端展示 os_info）。"""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_ym_app_admin.user_manage.models.log import UserLoginLogModel


async def fetch_latest_os_by_user_ids(
    db: AsyncSession, user_ids: list[int]
) -> dict[int, str | None]:
    """按 user_id 取用户最新一条登录记录的 os_info（以 login_log 主键 id 最大为最新）。"""
    if not user_ids:
        return {}

    subq = (
        select(
            UserLoginLogModel.user_id.label("uid"),
            func.max(UserLoginLogModel.id).label("mid"),
        )
        .where(UserLoginLogModel.user_id.in_(user_ids))
        .group_by(UserLoginLogModel.user_id)
    ).subquery()

    stmt = select(UserLoginLogModel.user_id, UserLoginLogModel.os_info).join(
        subq,
        (UserLoginLogModel.user_id == subq.c.uid)
        & (UserLoginLogModel.id == subq.c.mid),
    )
    result = await db.execute(stmt)
    return {row[0]: row[1] for row in result.all()}
