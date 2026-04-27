import asyncio
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.api.v1.module_ym_app_admin.feedback_manage.models.feedback import TerminalFeedbackModel
from app.api.v1.module_ym_app_admin.user_manage.models.favorite import UserFavoriteModel
from app.api.v1.module_ym_app_admin.user_manage.models.history_latest import UserHistoryLatestModel
from app.api.v1.module_ym_app_admin.user_manage.models.log import (
    UserBrowseLogModel,
    UserLoginLogModel,
    UserPlayLogModel,
)
from app.api.v1.module_ym_app_admin.user_manage.models.record import (
    UserBreathRecordModel,
    UserNapRecordModel,
    UserFocusRecordModel,
    UserMeditationRecordModel,
    UserSleepRecordModel,
)
from app.api.v1.module_ym_app_admin.user_manage.models.user import TerminalUserModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAdminDashboardEngagementSchema,
    TerminalAdminDashboardInteractionSchema,
    TerminalAdminDashboardOutSchema,
    TerminalAdminDashboardOverviewSchema,
    TerminalAdminDashboardRecentActivitySchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalDashboardFocusCardSchema,
    TerminalDashboardHeaderSchema,
    TerminalDashboardMeditationCardSchema,
    TerminalDashboardOutSchema,
    TerminalDashboardSleepCardSchema,
)
from app.core.logger import log


class TerminalDashboardStatsService:
    """终端用户业务数据看板聚合（可复用：C端本人 / 运营端指定用户）。"""

    @staticmethod
    def _minutes(seconds: int | None) -> int:
        if not seconds or seconds <= 0:
            return 0
        return int(round(seconds / 60))

    @staticmethod
    def _status_text(status: str | None) -> str:
        if status == "2":
            return "已注销"
        if status == "1":
            return "封禁"
        return "正常"

    @staticmethod
    async def _scalar_with_new_session(*, db: AsyncSession, stmt):
        """使用独立 session 执行聚合查询，避免同一 AsyncSession 并发冲突。"""
        bind = db.bind
        if bind is None:
            return None
        session_factory = async_sessionmaker(bind=bind, expire_on_commit=False)
        async with session_factory() as local_session:
            return (await local_session.execute(stmt)).scalar()

    @classmethod
    async def _count_with_fallback(cls, *, db: AsyncSession, stmt, metric_name: str) -> int:
        try:
            value = await cls._scalar_with_new_session(db=db, stmt=stmt)
            return int(value or 0)
        except Exception:
            log.exception("dashboard metric query failed: %s", metric_name)
            return 0

    @classmethod
    async def _time_with_fallback(
        cls, *, db: AsyncSession, stmt, metric_name: str
    ) -> datetime | None:
        try:
            value = await cls._scalar_with_new_session(db=db, stmt=stmt)
            return value if isinstance(value, datetime) else None
        except Exception:
            log.exception("dashboard metric query failed: %s", metric_name)
            return None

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

    @classmethod
    async def build_admin_dashboard_for_user(
        cls,
        *,
        db: AsyncSession,
        user: TerminalUserModel,
    ) -> dict:
        """
        运营端 Dashboard 聚合。
        性能护栏：独立查询必须并发执行，禁止串行 COUNT。
        """
        user_id = user.id
        tasks = [
            cls._time_with_fallback(
                db=db,
                metric_name="last_login_time",
                stmt=select(func.max(UserLoginLogModel.login_time)).where(
                    UserLoginLogModel.user_id == user_id
                ),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="sleep_record_total",
                stmt=select(func.count(UserSleepRecordModel.id)).where(
                    UserSleepRecordModel.user_id == user_id
                ),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="nap_record_total",
                stmt=select(func.count(UserNapRecordModel.id)).where(UserNapRecordModel.user_id == user_id),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="focus_record_total",
                stmt=select(func.count(UserFocusRecordModel.id)).where(
                    UserFocusRecordModel.user_id == user_id
                ),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="meditation_record_total",
                stmt=select(func.count(UserMeditationRecordModel.id)).where(
                    UserMeditationRecordModel.user_id == user_id
                ),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="breath_record_total",
                stmt=select(func.count(UserBreathRecordModel.id)).where(
                    UserBreathRecordModel.user_id == user_id
                ),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="feedback_total",
                stmt=select(func.count(TerminalFeedbackModel.id)).where(
                    TerminalFeedbackModel.user_id == user_id
                ),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="feedback_unread_total",
                stmt=select(func.count(TerminalFeedbackModel.id)).where(
                    TerminalFeedbackModel.user_id == user_id,
                    TerminalFeedbackModel.status == "UNREAD",
                ),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="favorite_total",
                stmt=select(func.count(UserFavoriteModel.id)).where(UserFavoriteModel.user_id == user_id),
            ),
            cls._count_with_fallback(
                db=db,
                metric_name="history_total",
                stmt=select(func.count(UserHistoryLatestModel.id)).where(
                    UserHistoryLatestModel.user_id == user_id
                ),
            ),
            cls._time_with_fallback(
                db=db,
                metric_name="last_feedback_time",
                stmt=select(func.max(TerminalFeedbackModel.created_time)).where(
                    TerminalFeedbackModel.user_id == user_id
                ),
            ),
            cls._time_with_fallback(
                db=db,
                metric_name="last_play_time",
                stmt=select(func.max(UserPlayLogModel.created_time)).where(UserPlayLogModel.user_id == user_id),
            ),
            cls._time_with_fallback(
                db=db,
                metric_name="last_browse_time",
                stmt=select(func.max(UserBrowseLogModel.created_time)).where(
                    UserBrowseLogModel.user_id == user_id
                ),
            ),
        ]
        (
            last_login_time,
            sleep_record_total,
            nap_record_total,
            focus_record_total,
            meditation_record_total,
            breath_record_total,
            feedback_total,
            feedback_unread_total,
            favorite_total,
            history_total,
            last_feedback_time,
            last_play_time,
            last_browse_time,
        ) = await asyncio.gather(*tasks)

        return TerminalAdminDashboardOutSchema(
            user_id=user_id,
            overview=TerminalAdminDashboardOverviewSchema(
                last_login_time=last_login_time or user.last_login,
                register_time=user.created_time,
                status=user.status or "0",
                status_text=cls._status_text(user.status),
            ),
            engagement_summary=TerminalAdminDashboardEngagementSchema(
                sleep_record_total=sleep_record_total,
                nap_record_total=nap_record_total,
                focus_record_total=focus_record_total,
                meditation_record_total=meditation_record_total,
                breath_record_total=breath_record_total,
            ),
            interaction_summary=TerminalAdminDashboardInteractionSchema(
                feedback_total=feedback_total,
                feedback_unread_total=feedback_unread_total,
                favorite_total=favorite_total,
                history_total=history_total,
            ),
            recent_activity=TerminalAdminDashboardRecentActivitySchema(
                last_feedback_time=last_feedback_time,
                last_play_time=last_play_time,
                last_browse_time=last_browse_time,
            ),
        ).model_dump(mode="json")
