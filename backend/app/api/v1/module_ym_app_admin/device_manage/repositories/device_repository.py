from collections.abc import Sequence

from pydantic import BaseModel

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.device_manage.models.device import TerminalDeviceModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.base_crud import CRUDBase


class TerminalDeviceCRUD(CRUDBase[TerminalDeviceModel, BaseModel, BaseModel]):
    def __init__(self, auth: AuthSchema | TerminalAuthSchema) -> None:
        super().__init__(model=TerminalDeviceModel, auth=auth)

    async def get_by_id_crud(self, id: int) -> TerminalDeviceModel | None:
        return await self.get(id=id, preload=[])

    async def list_my_devices_crud(self, user_id: int) -> Sequence[TerminalDeviceModel]:
        return await self.list(search={"user_id": user_id, "is_deleted": 0}, order_by=[{"id": "desc"}])
