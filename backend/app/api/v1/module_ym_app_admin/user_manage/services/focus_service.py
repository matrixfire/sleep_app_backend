from typing import Any

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.focus_repository import (
    UserFocusRecordCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.focus_schema import (
    TerminalFocusRecordCreateSchema,
    TerminalFocusRecordOutSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException


class TerminalFocusPreferenceService:
    """专注偏好能力（独立服务）。"""

    FIELDS = (
        "is_focus_on",
        "focus_duration",
        "focus_tag_ids",
        "focus_mode",
        "focus_music_url",
        "focus_music_bg",
        "tomato_short_rest",
        "tomato_long_rest",
    )

    @classmethod
    def filter_payload(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in payload.items() if k in cls.FIELDS}

    @classmethod
    def serialize(cls, pref: Any) -> dict[str, Any]:
        return {k: getattr(pref, k, None) for k in cls.FIELDS}


class TerminalFocusRecordService:
    """专注记录能力（触发 -> 落库 -> 查询回显）。"""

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
    def _build_real_duration(cls, data: TerminalFocusRecordCreateSchema) -> int:
        delta_seconds = int((data.focus_end - data.focus_start).total_seconds())
        if delta_seconds <= 0:
            raise CustomException(msg="focus_end 必须晚于 focus_start")
        if delta_seconds > cls.MAX_DURATION_SECONDS:
            raise CustomException(msg="专注时长不能超过 24 小时")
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
        data: TerminalFocusRecordCreateSchema,
    ) -> dict[str, Any]:
        user_id = cls._require_user(auth)
        real_duration = cls._build_real_duration(data)
        payload = data.model_dump(mode="python")
        payload["user_id"] = user_id
        payload["real_duration"] = real_duration
        row = await UserFocusRecordCRUD(cls._to_auth_schema(auth)).create_record_crud(payload)
        return TerminalFocusRecordOutSchema.model_validate(row, from_attributes=True).model_dump(
            mode="json"
        )

    @classmethod
    async def get_latest_record_service(cls, *, auth: TerminalAuthSchema) -> dict[str, Any]:
        user_id = cls._require_user(auth)
        row = await UserFocusRecordCRUD(cls._to_auth_schema(auth)).get_latest_by_user_id_crud(user_id)
        if row is None:
            return {}
        return TerminalFocusRecordOutSchema.model_validate(row, from_attributes=True).model_dump(
            mode="json"
        )
