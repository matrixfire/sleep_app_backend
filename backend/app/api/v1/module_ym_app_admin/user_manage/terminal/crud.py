from collections.abc import Sequence

from pydantic import BaseModel

from app.api.v1.module_ym_app_admin.user_manage.models.preference import UserPreferenceModel
from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.terminal.model import TerminalUserModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalProfileUpdateSchema,
    TerminalUserAdminUpdateSchema,
    TerminalUserCreateSchema,
)
from app.core.base_crud import CRUDBase


class TerminalUserCRUD(CRUDBase[TerminalUserModel, TerminalUserCreateSchema, TerminalProfileUpdateSchema]):
    """终端用户数据层（check_data_scope 须为 False，避免走运营端权限逻辑）"""

    def __init__(self, auth: TerminalAuthSchema) -> None:
        self.auth = auth
        super().__init__(model=TerminalUserModel, auth=auth)


class TerminalUserAdminCRUD(
    CRUDBase[TerminalUserModel, TerminalUserCreateSchema, TerminalUserAdminUpdateSchema]
):
    """运营端终端用户 CRUD（AuthSchema；terminal_user 无 created_id，数据范围不按创建人过滤）"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=TerminalUserModel, auth=auth)

    async def get_by_id_crud(self, id: int) -> TerminalUserModel | None:
        return await self.get(id=id, preload=[])

    async def get_list_crud(
        self,
        search: dict | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> Sequence[TerminalUserModel]:
        return await self.list(search=search, order_by=order_by)

    async def set_available_crud(self, ids: list[int], status: str) -> None:
        await self.set(ids=ids, status=status)


class UserPreferenceCRUD(CRUDBase[UserPreferenceModel, BaseModel, BaseModel]):
    """用户偏好设置 CRUD（当前用于详情聚合读取）。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserPreferenceModel, auth=auth)

    async def get_by_user_id_crud(self, user_id: int) -> UserPreferenceModel | None:
        return await self.get(user_id=user_id, preload=[])
