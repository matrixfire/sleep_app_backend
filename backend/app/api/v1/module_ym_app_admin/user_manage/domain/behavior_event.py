from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.log_repository import (
    UserBrowseLogCRUD,
    UserFavoriteLogCRUD,
    UserLoginLogCRUD,
    UserPlayLogCRUD,
    UserShareLogCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.models.user import TerminalUserModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException

BEHAVIOR_FAVORITE = "favorite"
BEHAVIOR_PLAY = "play"
BEHAVIOR_BROWSE = "browse"
BEHAVIOR_SHARE = "share"
BEHAVIOR_LOGIN = "login"
SUPPORTED_BEHAVIORS = (
    BEHAVIOR_FAVORITE,
    BEHAVIOR_PLAY,
    BEHAVIOR_BROWSE,
    BEHAVIOR_SHARE,
    BEHAVIOR_LOGIN,
)


@dataclass(frozen=True)
class _BehaviorSpec:
    allowed_fields: set[str]
    required_fields: set[str]
    defaults_factory: Callable[[TerminalUserModel], dict[str, Any]]


class TerminalBehaviorLogEventService:
    """统一行为记录写入服务（先落地 login，可平移到 browse/play/favorite/share）。"""

    @staticmethod
    def _gender_to_int(user: TerminalUserModel) -> int | None:
        try:
            return int(user.gender) if user.gender is not None else None
        except (TypeError, ValueError):
            return None

    _behavior_specs: dict[str, _BehaviorSpec] = {
        BEHAVIOR_FAVORITE: _BehaviorSpec(
            allowed_fields={
                "username",
                "nickname",
                "phone",
                "gender",
                "sound_id",
                "sound_name",
                "channel_name",
                "category_path",
                "action",
            },
            required_fields={"sound_id", "action"},
            defaults_factory=lambda user: {
                "username": user.openid[:12] if user.openid else None,
                "nickname": user.nickname,
                "phone": user.phone,
                "gender": TerminalBehaviorLogEventService._gender_to_int(user),
            },
        ),
        BEHAVIOR_PLAY: _BehaviorSpec(
            allowed_fields={
                "username",
                "nickname",
                "phone",
                "gender",
                "sound_id",
                "sound_name",
                "channel_name",
                "category_path",
                "audio_id",
                "progress",
                "duration",
            },
            required_fields={"sound_id"},
            defaults_factory=lambda user: {
                "username": user.openid[:12] if user.openid else None,
                "nickname": user.nickname,
                "phone": user.phone,
                "gender": TerminalBehaviorLogEventService._gender_to_int(user),
            },
        ),
        BEHAVIOR_BROWSE: _BehaviorSpec(
            allowed_fields={
                "username",
                "nickname",
                "phone",
                "gender",
                "sound_id",
                "sound_name",
                "channel_name",
                "category_path",
            },
            required_fields={"sound_id"},
            defaults_factory=lambda user: {
                "username": user.openid[:12] if user.openid else None,
                "nickname": user.nickname,
                "phone": user.phone,
                "gender": TerminalBehaviorLogEventService._gender_to_int(user),
            },
        ),
        BEHAVIOR_SHARE: _BehaviorSpec(
            allowed_fields={
                "username",
                "nickname",
                "phone",
                "gender",
                "sound_id",
                "sound_name",
                "channel_name",
                "category_path",
                "share_type",
            },
            required_fields={"sound_id"},
            defaults_factory=lambda user: {
                "username": user.openid[:12] if user.openid else None,
                "nickname": user.nickname,
                "phone": user.phone,
                "gender": TerminalBehaviorLogEventService._gender_to_int(user),
            },
        ),
        BEHAVIOR_LOGIN: _BehaviorSpec(
            allowed_fields={
                "username",
                "nickname",
                "session_id",
                "login_type",
                "ip_address",
                "login_location",
                "os_info",
                "login_time",
            },
            required_fields={"login_time"},
            defaults_factory=lambda user: {
                "username": user.openid[:12] if user.openid else None,
                "nickname": user.nickname,
                "login_time": datetime.now(),
            },
        ),
    }

    @classmethod
    def build_behavior_payload(
        cls,
        *,
        behavior_type: str,
        specific_user: TerminalUserModel,
        resource_dict: dict[str, Any] | None,
    ) -> dict[str, Any]:
        """根据行为类型构建入库 payload：白名单过滤 + 默认值补齐 + 必填校验。"""
        spec = cls._behavior_specs.get(behavior_type)
        if not spec:
            raise CustomException(
                msg=f"不支持的行为类型: {behavior_type}，当前支持: {', '.join(SUPPORTED_BEHAVIORS)}"
            )

        payload: dict[str, Any] = {"user_id": specific_user.id}
        payload.update(spec.defaults_factory(specific_user))

        source = resource_dict or {}
        for field in spec.allowed_fields:
            if field in source:
                payload[field] = source[field]

        missing_fields = [
            field
            for field in spec.required_fields
            if payload.get(field) is None or payload.get(field) == ""
        ]
        if missing_fields:
            raise CustomException(msg=f"行为日志缺少必填字段: {', '.join(missing_fields)}")

        return payload

    @classmethod
    async def set_behavior_log(
        cls,
        *,
        auth: TerminalAuthSchema,
        behavior_type: str,
        specific_user: TerminalUserModel,
        resource_dict: dict[str, Any] | None = None,
    ) -> int:
        """统一行为记录写入入口。"""
        payload = cls.build_behavior_payload(
            behavior_type=behavior_type,
            specific_user=specific_user,
            resource_dict=resource_dict,
        )
        write_auth = AuthSchema(db=auth.db, user=None, check_data_scope=False)

        if behavior_type == BEHAVIOR_FAVORITE:
            row = await UserFavoriteLogCRUD(write_auth).create(payload)
            return int(row.id)

        if behavior_type == BEHAVIOR_PLAY:
            row = await UserPlayLogCRUD(write_auth).create(payload)
            return int(row.id)

        if behavior_type == BEHAVIOR_BROWSE:
            row = await UserBrowseLogCRUD(write_auth).create(payload)
            return int(row.id)

        if behavior_type == BEHAVIOR_SHARE:
            row = await UserShareLogCRUD(write_auth).create(payload)
            return int(row.id)

        if behavior_type == BEHAVIOR_LOGIN:
            row = await UserLoginLogCRUD(write_auth).create(payload)
            return int(row.id)

        raise CustomException(msg=f"行为类型未实现: {behavior_type}")
