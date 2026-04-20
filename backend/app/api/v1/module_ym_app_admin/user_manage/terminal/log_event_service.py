from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.terminal.log_crud import UserLoginLogCRUD
from app.api.v1.module_ym_app_admin.user_manage.terminal.model import TerminalUserModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException

BEHAVIOR_LOGIN = "login"
SUPPORTED_BEHAVIORS = (BEHAVIOR_LOGIN,)


@dataclass(frozen=True)
class _BehaviorSpec:
    allowed_fields: set[str]
    required_fields: set[str]
    defaults_factory: Callable[[TerminalUserModel], dict[str, Any]]


class TerminalBehaviorLogEventService:
    """统一行为记录写入服务（先落地 login，可平移到 browse/play/favorite/share）。"""

    _behavior_specs: dict[str, _BehaviorSpec] = {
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

        if behavior_type == BEHAVIOR_LOGIN:
            write_auth = AuthSchema(db=auth.db, user=None, check_data_scope=False)
            row = await UserLoginLogCRUD(write_auth).create(payload)
            return int(row.id)

        raise CustomException(msg=f"行为类型未实现: {behavior_type}")
