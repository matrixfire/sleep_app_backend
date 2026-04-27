from datetime import datetime

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.history_latest_repository import (
    UserHistoryLatestCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.resource_types import RESOURCE_TYPES
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.logger import log


class HistoryLatestWriterService:
    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @staticmethod
    def _resource_type_from_payload(payload: dict) -> str:
        value = (payload.get("resource_type") or "").upper()
        if value in RESOURCE_TYPES:
            return value
        return "SOUND"

    @staticmethod
    def _resource_id_from_payload(payload: dict) -> str:
        value = payload.get("resource_id")
        if value not in (None, ""):
            return str(value)
        if payload.get("sound_id") is not None:
            return str(payload["sound_id"])
        return ""

    @classmethod
    async def upsert_latest_from_behavior(
        cls,
        *,
        auth: TerminalAuthSchema,
        payload: dict,
        action_type: str,
    ) -> None:
        if not auth.user:
            return
        resource_type = cls._resource_type_from_payload(payload)
        resource_id = cls._resource_id_from_payload(payload)
        if not resource_id:
            log.error(
                "history_latest upsert skipped: missing resource_id user_id={} action_type={} payload={}",
                getattr(auth.user, "id", None),
                action_type,
                payload,
            )
            return
        safe_action_type = action_type.upper()
        if safe_action_type not in {"BROWSE", "PLAY"}:
            safe_action_type = "BROWSE"

        upsert_payload = {
            "user_id": int(auth.user.id),
            "resource_type": resource_type,
            "resource_id": resource_id,
            "resource_title": payload.get("resource_title") or payload.get("sound_name"),
            "resource_cover_url": payload.get("resource_cover_url"),
            "category_code": payload.get("category_code"),
            "last_action_type": safe_action_type,
            "last_action_time": datetime.now(),
            "last_play_progress": payload.get("progress") if safe_action_type == "PLAY" else None,
            "last_play_duration": payload.get("duration") if safe_action_type == "PLAY" else None,
        }
        try:
            await UserHistoryLatestCRUD(cls._to_auth_schema(auth)).upsert_latest(upsert_payload)
        except Exception as e:
            log.error(
                "history_latest upsert failed user_id={} action_type={} resource_type={} resource_id={} err={}",
                int(auth.user.id),
                safe_action_type,
                resource_type,
                resource_id,
                e,
            )
