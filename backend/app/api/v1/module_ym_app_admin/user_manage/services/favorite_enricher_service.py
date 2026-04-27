from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.favorite_repository import (
    UserFavoriteCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema


class FavoriteEnricherService:
    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @staticmethod
    def _user_id(auth: TerminalAuthSchema) -> int | None:
        return int(auth.user.id) if auth.user else None

    @classmethod
    async def is_favorited(
        cls, *, auth: TerminalAuthSchema, resource_type: str, resource_id: str
    ) -> bool:
        user_id = cls._user_id(auth)
        if not user_id:
            return False
        row = await UserFavoriteCRUD(cls._to_auth_schema(auth)).get_by_user_resource(
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
        )
        return row is not None
