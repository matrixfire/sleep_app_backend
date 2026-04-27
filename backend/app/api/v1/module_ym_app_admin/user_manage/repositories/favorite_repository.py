from collections.abc import Sequence

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.favorite import UserFavoriteModel
from app.core.base_crud import CRUDBase


class UserFavoriteCRUD(CRUDBase[UserFavoriteModel, dict, dict]):
    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserFavoriteModel, auth=auth)

    async def get_by_user_resource(
        self, *, user_id: int, resource_type: str, resource_id: str
    ) -> UserFavoriteModel | None:
        return await self.get(
            preload=[],
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
        )

    async def list_by_user(
        self, *, user_id: int, resource_type: str | None = None
    ) -> Sequence[UserFavoriteModel]:
        search: dict = {"user_id": ("eq", user_id)}
        if resource_type:
            search["resource_type"] = ("eq", resource_type)
        return await self.list(search=search, order_by=[{"id": "desc"}], preload=[])

    async def delete_by_user_resource(
        self, *, user_id: int, resource_type: str, resource_id: str
    ) -> None:
        row = await self.get_by_user_resource(
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
        )
        if not row:
            return
        await self.delete(ids=[int(row.id)])
