from typing import Any

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.breath_repository import (
    UserBreathRecordCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.breath_schema import (
    TerminalBreathRecordCreateSchema,
    TerminalBreathRecordOutSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException


class TerminalBreathPreferenceService:
    """呼吸偏好能力（独立服务）。"""

    FIELDS = (
        "is_breath_on",
        "breath_duration",
        "is_breath_sound_on",
        "is_breath_vibrate_on",
        "breath_sound_url",
        "breath_sound_bg",
    )

    @classmethod
    def filter_payload(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in payload.items() if k in cls.FIELDS}

    @classmethod
    def serialize(cls, pref: Any) -> dict[str, Any]:
        return {k: getattr(pref, k, None) for k in cls.FIELDS}


class TerminalBreathRecordService:
    """呼吸记录能力（触发 -> 落库 -> 查询回显）。"""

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
    def _build_real_duration(cls, data: TerminalBreathRecordCreateSchema) -> int:
        delta_seconds = int((data.breath_end - data.breath_start).total_seconds())
        if delta_seconds <= 0:
            raise CustomException(msg="breath_end 必须晚于 breath_start")
        if delta_seconds > cls.MAX_DURATION_SECONDS:
            raise CustomException(msg="呼吸时长不能超过 24 小时")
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
        data: TerminalBreathRecordCreateSchema,
    ) -> dict[str, Any]:
        user_id = cls._require_user(auth)
        real_duration = cls._build_real_duration(data)
        payload = data.model_dump(mode="python")
        payload["user_id"] = user_id
        payload["real_duration"] = real_duration
        row = await UserBreathRecordCRUD(cls._to_auth_schema(auth)).create_record_crud(payload)
        return TerminalBreathRecordOutSchema.model_validate(row, from_attributes=True).model_dump(
            mode="json"
        )

    @classmethod
    async def get_latest_record_service(cls, *, auth: TerminalAuthSchema) -> dict[str, Any]:
        user_id = cls._require_user(auth)
        row = await UserBreathRecordCRUD(cls._to_auth_schema(auth)).get_latest_by_user_id_crud(user_id)
        if row is None:
            return {}
        return TerminalBreathRecordOutSchema.model_validate(row, from_attributes=True).model_dump(
            mode="json"
        )
