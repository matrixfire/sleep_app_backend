from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_ym_app_admin.user_manage.models.record import (
    UserFocusRecordModel,
    UserMeditationRecordModel,
    UserSleepRecordModel,
)
from app.api.v1.module_ym_app_admin.user_manage.models.user import TerminalUserModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalDashboardFocusCardSchema,
    TerminalDashboardHeaderSchema,
    TerminalDashboardMeditationCardSchema,
    TerminalDashboardOutSchema,
    TerminalDashboardSleepCardSchema,
)


class TerminalDashboardStatsService:
    """终端用户业务数据看板聚合（可复用：C端本人 / 运营端指定用户）。"""

    @staticmethod
    def _minutes(seconds: int | None) -> int:
        if not seconds or seconds <= 0:
            return 0
        return int(round(seconds / 60))

    @classmethod
    async def _sleep_card(
        cls, *, db: AsyncSession, target_user_id: int
    ) -> TerminalDashboardSleepCardSchema:
        stmt = select(
            func.coalesce(func.sum(UserSleepRecordModel.real_duration), 0),
            func.coalesce(func.avg(UserSleepRecordModel.real_duration), 0),
            func.coalesce(func.avg(UserSleepRecordModel.score), 0),
        ).where(UserSleepRecordModel.user_id == target_user_id)
        total_seconds, avg_seconds, avg_score = (await db.execute(stmt)).one()
        return TerminalDashboardSleepCardSchema(
            avg_minutes=cls._minutes(int(avg_seconds or 0)),
            avg_quality=int(round(float(avg_score or 0))),
            total_minutes=cls._minutes(int(total_seconds or 0)),
        )

    @classmethod
    async def _duration_card(
        cls,
        *,
        db: AsyncSession,
        target_user_id: int,
        model,
        start_field,
    ) -> tuple[int, int, int]:
        duration_stmt = select(
            func.coalesce(func.sum(model.real_duration), 0),
            func.coalesce(func.avg(model.real_duration), 0),
            func.count(model.id),
        ).where(model.user_id == target_user_id)
        total_seconds, avg_seconds, total_count = (await db.execute(duration_stmt)).one()

        active_days_stmt = select(func.count(func.distinct(func.date(start_field)))).where(
            model.user_id == target_user_id
        )
        active_days = (await db.execute(active_days_stmt)).scalar_one()
        avg_count = int(round(total_count / active_days)) if active_days else 0
        return cls._minutes(int(total_seconds or 0)), cls._minutes(int(avg_seconds or 0)), avg_count

    @classmethod
    async def build_dashboard_for_user(
        cls,
        *,
        db: AsyncSession,
        user: TerminalUserModel,
    ) -> dict:
        days_with_mf = 1
        if user.created_time:
            delta_days = (datetime.now().date() - user.created_time.date()).days
            days_with_mf = max(delta_days + 1, 1)

        header = TerminalDashboardHeaderSchema(
            nickname=user.nickname or "MF用户",
            avatar_url=user.avatar_url,
            days_with_mf=days_with_mf,
        )
        sleep = await cls._sleep_card(db=db, target_user_id=user.id)

        meditation_total, meditation_avg, meditation_avg_count = await cls._duration_card(
            db=db,
            target_user_id=user.id,
            model=UserMeditationRecordModel,
            start_field=UserMeditationRecordModel.meditation_start,
        )
        meditation = TerminalDashboardMeditationCardSchema(
            avg_minutes=meditation_avg,
            avg_count=meditation_avg_count,
            total_minutes=meditation_total,
        )

        focus_total, focus_avg, focus_avg_count = await cls._duration_card(
            db=db,
            target_user_id=user.id,
            model=UserFocusRecordModel,
            start_field=UserFocusRecordModel.focus_start,
        )
        focus = TerminalDashboardFocusCardSchema(
            avg_minutes=focus_avg,
            avg_count=focus_avg_count,
            total_minutes=focus_total,
        )

        return TerminalDashboardOutSchema(
            header=header,
            sleep=sleep,
            meditation=meditation,
            focus=focus,
        ).model_dump(mode="json")
