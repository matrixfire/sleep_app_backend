from app.api.v1.module_ym_app_admin.device_manage.repositories.device_repository import (
    TerminalDeviceCRUD,
)
from app.api.v1.module_ym_app_admin.device_manage.schemas.client_schema import (
    TerminalDeviceBindSchema,
    TerminalDeviceItemSchema,
    TerminalDeviceUnbindSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException


class TerminalDeviceClientService:
    @classmethod
    async def bind_device_service(cls, *, auth: TerminalAuthSchema, data: TerminalDeviceBindSchema) -> dict:
        row = await TerminalDeviceCRUD(auth).create(
            {
                "user_id": int(auth.user.id),
                "device_sn": data.device_sn,
                "device_type": data.device_type,
                "status": data.status,
            }
        )
        return TerminalDeviceItemSchema.model_validate(row, from_attributes=True).model_dump(mode="json")

    @classmethod
    async def unbind_device_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalDeviceUnbindSchema
    ) -> None:
        crud = TerminalDeviceCRUD(auth)
        row = await crud.get_by_id_crud(id=data.device_id)
        if not row or row.is_deleted == 1 or int(row.user_id) != int(auth.user.id):
            raise CustomException(msg="设备不存在或无权限解绑")
        await crud.update(id=row.id, data={"is_deleted": 1})

    @classmethod
    async def list_my_device_service(cls, *, auth: TerminalAuthSchema) -> list[dict]:
        rows = await TerminalDeviceCRUD(auth).list_my_devices_crud(user_id=int(auth.user.id))
        return [
            TerminalDeviceItemSchema.model_validate(row, from_attributes=True).model_dump(mode="json")
            for row in rows
        ]
