from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.history_latest_repository import (
    UserHistoryLatestCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.history_schema import (
    HistoryDeleteQueryParam,
    HistoryListItemSchema,
    HistoryListQueryParam,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException


class TerminalHistoryService:
    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @staticmethod
    def _require_user_id(auth: TerminalAuthSchema) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        return int(auth.user.id)

    @classmethod
    async def list_history_service(
        cls, *, auth: TerminalAuthSchema, search: HistoryListQueryParam | None = None
    ) -> list[dict]:
        user_id = cls._require_user_id(auth)
        action_type = search.action_type[1] if search and getattr(search, "action_type", None) else None
        resource_type = search.resource_type[1] if search and getattr(search, "resource_type", None) else None
        category_code = search.category_code[1] if search and getattr(search, "category_code", None) else None
        rows = await UserHistoryLatestCRUD(cls._to_auth_schema(auth)).list_by_user(
            user_id=user_id,
            action_type=action_type,
            resource_type=resource_type,
            category_code=category_code,
        )
        return [
            HistoryListItemSchema.model_validate(row, from_attributes=True).model_dump(mode="json")
            for row in rows
        ]

    @classmethod
    async def delete_history_service(
        cls, *, auth: TerminalAuthSchema, search: HistoryDeleteQueryParam
    ) -> None:
        user_id = cls._require_user_id(auth)
        crud = UserHistoryLatestCRUD(cls._to_auth_schema(auth))
        if int(search.delete_all) == 1:
            await crud.delete_by_user(user_id=user_id)
            return
        await crud.delete_by_filter(
            user_id=user_id,
            action_type=search.action_type,
            resource_type=search.resource_type,
            resource_id=search.resource_id,
        )
