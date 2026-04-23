from pydantic import BaseModel

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.preference import UserPreferenceModel
from app.core.base_crud import CRUDBase


class UserPreferenceCRUD(CRUDBase[UserPreferenceModel, BaseModel, BaseModel]):
    """用户偏好设置 CRUD（当前用于详情聚合读取）。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserPreferenceModel, auth=auth)

    async def get_by_user_id_crud(self, user_id: int) -> UserPreferenceModel | None:
        return await self.get(user_id=user_id, preload=[])

    async def create_by_user_id_crud(self, user_id: int) -> UserPreferenceModel:
        return await self.create({"user_id": user_id})

    async def update_by_user_id_crud(self, user_id: int, data: dict) -> UserPreferenceModel:
        row = await self.get_by_user_id_crud(user_id)
        if row:
            return await self.update(id=row.id, data=data)
        created = await self.create_by_user_id_crud(user_id)
        if not data:
            return created
        return await self.update(id=created.id, data=data)
