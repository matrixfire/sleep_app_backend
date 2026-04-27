from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.favorite_repository import (
    UserFavoriteCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.favorite_schema import (
    FavoriteCreateSchema,
    FavoriteListItemSchema,
    FavoriteListQueryParam,
    FavoriteOutSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException


class TerminalFavoriteService:
    @staticmethod
    def _compat_sound_id(resource_type: str, resource_id: str) -> int:
        if resource_type == "SOUND" and str(resource_id).isdigit():
            return int(resource_id)
        return 0

    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @staticmethod
    def _require_user_id(auth: TerminalAuthSchema) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        return int(auth.user.id)

    @classmethod
    async def favorite_resource_service(cls, *, auth: TerminalAuthSchema, data: FavoriteCreateSchema) -> dict:
        user_id = cls._require_user_id(auth)
        crud = UserFavoriteCRUD(cls._to_auth_schema(auth))
        current = await crud.get_by_user_resource(
            user_id=user_id,
            resource_type=data.resource_type,
            resource_id=data.resource_id,
        )
        if current:
            row = await crud.update(
                id=int(current.id),
                data={
                    "resource_title": data.resource_title,
                    "resource_cover_url": data.resource_cover_url,
                },
            )
        else:
            row = await crud.create(
                {
                    "user_id": user_id,
                    "sound_id": cls._compat_sound_id(data.resource_type, data.resource_id),
                    "resource_type": data.resource_type,
                    "resource_id": data.resource_id,
                    "resource_title": data.resource_title,
                    "resource_cover_url": data.resource_cover_url,
                }
            )
        return FavoriteOutSchema.model_validate(row, from_attributes=True).model_dump(mode="json")

    @classmethod
    async def unfavorite_resource_service(
        cls, *, auth: TerminalAuthSchema, resource_type: str, resource_id: str
    ) -> None:
        user_id = cls._require_user_id(auth)
        await UserFavoriteCRUD(cls._to_auth_schema(auth)).delete_by_user_resource(
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
        )

    @classmethod
    async def list_favorite_service(
        cls, *, auth: TerminalAuthSchema, search: FavoriteListQueryParam | None = None
    ) -> list[dict]:
        user_id = cls._require_user_id(auth)
        resource_type = search.resource_type[1] if search and getattr(search, "resource_type", None) else None
        rows = await UserFavoriteCRUD(cls._to_auth_schema(auth)).list_by_user(
            user_id=user_id, resource_type=resource_type
        )
        return [
            FavoriteListItemSchema.model_validate(row, from_attributes=True).model_dump(mode="json")
            for row in rows
        ]
