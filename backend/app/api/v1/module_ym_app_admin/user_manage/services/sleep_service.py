from datetime import datetime
from typing import Any

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.sleep_repository import (
    UserSleepRecordCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.sleep_schema import (
    TerminalSleepRecordCreateSchema,
    TerminalSleepRecordOutSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException


class TerminalSleepPreferenceService:
    """睡眠偏好能力（独立服务）。"""

    FIELDS = (
        "is_sleep_on",
        "sleep_volume",
        "sleep_alarm_url",
        "sleep_alarm_bg",
        "sleep_wake_url",
        "sleep_wake_bg",
        "sleep_sound_url",
        "sleep_sound_bg",
        "is_sleep_vibrate_on",
        "is_sleep_auto_play",
    )

    @classmethod
    def filter_payload(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in payload.items() if k in cls.FIELDS}

    @classmethod
    def serialize(cls, pref: Any) -> dict[str, Any]:
        return {k: getattr(pref, k, None) for k in cls.FIELDS}


class TerminalSleepRecordService:
    """睡眠记录能力（触发 -> 落库 -> 查询回显）。"""

    MAX_DURATION_SECONDS = 24 * 60 * 60

    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @staticmethod
    def _require_user(auth: TerminalAuthSchema) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        return auth.user.id

    @classmethod
    def _build_real_duration(cls, data: TerminalSleepRecordCreateSchema) -> int:
        delta_seconds = int((data.sleep_end - data.sleep_start).total_seconds())
        if delta_seconds <= 0:
            raise CustomException(msg="sleep_end 必须晚于 sleep_start")
        if delta_seconds > cls.MAX_DURATION_SECONDS:
            raise CustomException(msg="睡眠时长不能超过 24 小时")
        if data.real_duration is None:
            return delta_seconds
        if data.real_duration > cls.MAX_DURATION_SECONDS:
            raise CustomException(msg="real_duration 不能超过 24 小时")
        return data.real_duration

    @classmethod
    async def create_record_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        data: TerminalSleepRecordCreateSchema,
    ) -> dict[str, Any]:
        user_id = cls._require_user(auth)
        real_duration = cls._build_real_duration(data)
        payload = data.model_dump(mode="python")
        payload["user_id"] = user_id
        payload["real_duration"] = real_duration
        row = await UserSleepRecordCRUD(cls._to_auth_schema(auth)).create_record_crud(payload)
        return TerminalSleepRecordOutSchema.model_validate(row, from_attributes=True).model_dump(
            mode="json"
        )

    @classmethod
    async def get_latest_record_service(cls, *, auth: TerminalAuthSchema) -> dict[str, Any]:
        user_id = cls._require_user(auth)
        row = await UserSleepRecordCRUD(cls._to_auth_schema(auth)).get_latest_by_user_id_crud(user_id)
        if row is None:
            return {}
        return TerminalSleepRecordOutSchema.model_validate(row, from_attributes=True).model_dump(
            mode="json"
        )
