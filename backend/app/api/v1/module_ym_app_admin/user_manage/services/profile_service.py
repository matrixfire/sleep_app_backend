from datetime import datetime

from sqlalchemy import func, select

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.preference_repository import (
    UserPreferenceCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.models.record import (
    UserFocusRecordModel,
    UserMeditationRecordModel,
    UserSleepRecordModel,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.user_repository import (
    TerminalUserCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalDashboardFocusCardSchema,
    TerminalDashboardHeaderSchema,
    TerminalDashboardMeditationCardSchema,
    TerminalDashboardOutSchema,
    TerminalDashboardSleepCardSchema,
    TerminalPreferenceOutSchema,
    TerminalPreferenceUpdateSchema,
    TerminalProfileOutSchema,
    TerminalProfileUpdateSchema,
)
from app.core.exceptions import CustomException


class TerminalUserProfileService:
    """终端用户资料（仅本人）"""

    @staticmethod
    def _minutes(seconds: int | None) -> int:
        if not seconds or seconds <= 0:
            return 0
        return int(round(seconds / 60))

    @classmethod
    async def _sleep_card(cls, *, auth: TerminalAuthSchema) -> TerminalDashboardSleepCardSchema:
        assert auth.user is not None
        stmt = select(
            func.coalesce(func.sum(UserSleepRecordModel.real_duration), 0),
            func.coalesce(func.avg(UserSleepRecordModel.real_duration), 0),
            func.coalesce(func.avg(UserSleepRecordModel.score), 0),
        ).where(UserSleepRecordModel.user_id == auth.user.id)
        total_seconds, avg_seconds, avg_score = (await auth.db.execute(stmt)).one()
        return TerminalDashboardSleepCardSchema(
            avg_minutes=cls._minutes(int(avg_seconds or 0)),
            avg_quality=int(round(float(avg_score or 0))),
            total_minutes=cls._minutes(int(total_seconds or 0)),
        )

    @classmethod
    async def _duration_card(
        cls,
        *,
        auth: TerminalAuthSchema,
        model,
        start_field,
    ) -> tuple[int, int, int]:
        assert auth.user is not None
        duration_stmt = select(
            func.coalesce(func.sum(model.real_duration), 0),
            func.coalesce(func.avg(model.real_duration), 0),
            func.count(model.id),
        ).where(model.user_id == auth.user.id)
        total_seconds, avg_seconds, total_count = (await auth.db.execute(duration_stmt)).one()

        active_days_stmt = select(func.count(func.distinct(func.date(start_field)))).where(
            model.user_id == auth.user.id
        )
        active_days = (await auth.db.execute(active_days_stmt)).scalar_one()
        avg_count = int(round(total_count / active_days)) if active_days else 0
        return cls._minutes(int(total_seconds or 0)), cls._minutes(int(avg_seconds or 0)), avg_count

    @classmethod
    async def get_dashboard_service(cls, *, auth: TerminalAuthSchema) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)

        days_with_mf = 1
        if auth.user.created_time:
            delta_days = (datetime.now().date() - auth.user.created_time.date()).days
            days_with_mf = max(delta_days + 1, 1)

        header = TerminalDashboardHeaderSchema(
            nickname=auth.user.nickname or "MF用户",
            avatar_url=auth.user.avatar_url,
            days_with_mf=days_with_mf,
        )
        sleep = await cls._sleep_card(auth=auth)

        meditation_total, meditation_avg, meditation_avg_count = await cls._duration_card(
            auth=auth,
            model=UserMeditationRecordModel,
            start_field=UserMeditationRecordModel.meditation_start,
        )
        meditation = TerminalDashboardMeditationCardSchema(
            avg_minutes=meditation_avg,
            avg_count=meditation_avg_count,
            total_minutes=meditation_total,
        )

        focus_total, focus_avg, focus_avg_count = await cls._duration_card(
            auth=auth,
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
    async def get_profile_service(cls, *, auth: TerminalAuthSchema) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        # mode="json"：把 date/datetime 转成字符串，避免 SuccessResponse -> json.dumps 报错
        return TerminalProfileOutSchema.model_validate(auth.user).model_dump(mode="json")

    @classmethod
    async def update_profile_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        data: TerminalProfileUpdateSchema,
    ) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        user = await TerminalUserCRUD(auth).update(id=auth.user.id, data=data)
        return TerminalProfileOutSchema.model_validate(user).model_dump(mode="json")

    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @classmethod
    async def _ensure_preference_row(cls, *, auth: TerminalAuthSchema):
        assert auth.user is not None
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.get_by_user_id_crud(auth.user.id)
        if pref:
            return pref
        return await pref_crud.create_by_user_id_crud(auth.user.id)

    @classmethod
    async def get_preference_service(cls, *, auth: TerminalAuthSchema) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        pref = await cls._ensure_preference_row(auth=auth)
        return TerminalPreferenceOutSchema.model_validate(pref, from_attributes=True).model_dump(
            mode="json"
        )

    @classmethod
    async def update_preference_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        data: TerminalPreferenceUpdateSchema,
    ) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        payload = data.model_dump(exclude_unset=True)
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.update_by_user_id_crud(auth.user.id, payload)
        return TerminalPreferenceOutSchema.model_validate(pref, from_attributes=True).model_dump(
            mode="json"
        )


class TerminalPhoneBindPlaceholder:
    """
    预留：微信小程序手机号绑定（getPhoneNumber）。

    后续实现步骤概要：
    1. 小程序 button open-type=getPhoneNumber 拿到 code；
    2. 后端调用微信 phonenumber.getPhoneNumber；
    3. 校验当前终端登录态后写入 TerminalUserModel.phone。
    """

    @classmethod
    async def bind_phone_not_implemented(cls, **_kwargs: object) -> None:
        raise CustomException(
            msg="手机号绑定功能尚未开放，敬请期待",
            data={"doc": "TerminalPhoneBindPlaceholder.bind_phone_not_implemented"},
        )
