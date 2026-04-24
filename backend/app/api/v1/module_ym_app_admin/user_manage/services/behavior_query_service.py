from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.behavior_query_repository import (
    UserBrowseHistoryCRUD,
    UserFavoriteHistoryCRUD,
    UserPlayHistoryCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.behavior_schema import (
    TerminalBrowseHistoryListItemSchema,
    TerminalFavoriteListItemSchema,
    TerminalPlayHistoryListItemSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException


class TerminalBehaviorQueryService:
    """终端：我的收藏/历史查询服务。"""

    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @staticmethod
    def _require_user_id(auth: TerminalAuthSchema) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        return auth.user.id

    @classmethod
    async def get_favorite_list_service(cls, *, auth: TerminalAuthSchema) -> list[dict]:
        user_id = cls._require_user_id(auth)
        rows = await UserFavoriteHistoryCRUD(cls._to_auth_schema(auth)).get_by_user_id_crud(user_id)

        # 从最新到最旧扫描，按 sound_id 保留第一条事件作为“当前态”
        latest_by_sound: dict[int, object] = {}
        for row in rows:
            if row.sound_id in latest_by_sound:
                continue
            latest_by_sound[row.sound_id] = row

        out: list[dict] = []
        for row in latest_by_sound.values():
            if int(getattr(row, "action", 0)) != 1:
                continue
            out.append(
                TerminalFavoriteListItemSchema(
                    sound_id=row.sound_id,
                    sound_name=row.sound_name,
                    channel_name=row.channel_name,
                    category_path=row.category_path,
                    created_time=row.created_time,
                ).model_dump(mode="json")
            )
        return out

    @classmethod
    async def get_play_history_service(cls, *, auth: TerminalAuthSchema) -> list[dict]:
        user_id = cls._require_user_id(auth)
        rows = await UserPlayHistoryCRUD(cls._to_auth_schema(auth)).get_by_user_id_crud(user_id)
        return [
            TerminalPlayHistoryListItemSchema(
                sound_id=row.sound_id,
                sound_name=row.sound_name,
                channel_name=row.channel_name,
                category_path=row.category_path,
                progress=row.progress,
                duration=row.duration,
                created_time=row.created_time,
            ).model_dump(mode="json")
            for row in rows
        ]

    @classmethod
    async def get_browse_history_service(cls, *, auth: TerminalAuthSchema) -> list[dict]:
        user_id = cls._require_user_id(auth)
        rows = await UserBrowseHistoryCRUD(cls._to_auth_schema(auth)).get_by_user_id_crud(user_id)
        return [
            TerminalBrowseHistoryListItemSchema(
                sound_id=row.sound_id,
                sound_name=row.sound_name,
                channel_name=row.channel_name,
                category_path=row.category_path,
                created_time=row.created_time,
            ).model_dump(mode="json")
            for row in rows
        ]
