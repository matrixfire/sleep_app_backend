from collections.abc import Sequence

from sqlalchemy import func, select

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.mix import UserMixItemModel, UserMixModel
from app.core.base_crud import CRUDBase


class UserMixCRUD(CRUDBase[UserMixModel, dict, dict]):
    """混音主表 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserMixModel, auth=auth)

    async def create_mix_crud(self, payload: dict) -> UserMixModel:
        return await self.create(payload)

    async def get_by_id_crud(self, id: int) -> UserMixModel | None:
        return await self.get(id=id, preload=[])

    async def get_list_by_user_id_crud(self, user_id: int) -> Sequence[UserMixModel]:
        return await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"id": "desc"}],
        )

    async def count_by_user_id_crud(self, user_id: int) -> int:
        stmt = select(func.count(UserMixModel.id)).where(
            UserMixModel.user_id == user_id,
            UserMixModel.is_deleted == 0,
        )
        return int((await self.auth.db.execute(stmt)).scalar() or 0)

    async def update_mix_crud(self, id: int, payload: dict) -> UserMixModel:
        return await self.update(id=id, data=payload)

    async def delete_mix_crud(self, id: int) -> None:
        await self.delete(ids=[id])


class UserMixItemCRUD(CRUDBase[UserMixItemModel, dict, dict]):
    """混音明细表 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserMixItemModel, auth=auth)

    async def create_item_crud(self, payload: dict) -> UserMixItemModel:
        return await self.create(payload)

    async def list_by_mix_id_crud(self, mix_id: int) -> Sequence[UserMixItemModel]:
        return await self.list(
            search={"mix_id": ("eq", mix_id)},
            order_by=[{"id": "asc"}],
        )

    async def delete_by_mix_id_crud(self, mix_id: int) -> None:
        rows = await self.list_by_mix_id_crud(mix_id)
        if not rows:
            return
        await self.delete(ids=[row.id for row in rows])
