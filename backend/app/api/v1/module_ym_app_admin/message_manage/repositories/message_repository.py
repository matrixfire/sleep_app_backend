from collections.abc import Sequence

from pydantic import BaseModel

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.message_manage.models.message import TerminalMessageModel
from app.core.base_crud import CRUDBase


class TerminalMessageCRUD(CRUDBase[TerminalMessageModel, BaseModel, BaseModel]):
    """运营端消息管理 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=TerminalMessageModel, auth=auth)

    async def get_by_id_crud(self, id: int) -> TerminalMessageModel | None:
        return await self.get(id=id, preload=[])

    async def get_list_crud(
        self,
        search: dict | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> Sequence[TerminalMessageModel]:
        return await self.list(search=search, order_by=order_by)
