from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.device_manage.repositories.device_repository import (
    TerminalDeviceCRUD,
)
from app.api.v1.module_ym_app_admin.device_manage.schemas.admin_schema import (
    TerminalDeviceAdminItemSchema,
    TerminalDeviceAdminQueryParam,
)


class TerminalDeviceAdminService:
    @staticmethod
    def _build_search(search: TerminalDeviceAdminQueryParam | None) -> dict:
        if not search:
            return {}
        out: dict = {"is_deleted": 0}
        for key in ("user_id", "device_sn", "device_type", "status"):
            val = getattr(search, key, None)
            if isinstance(val, tuple) and len(val) >= 2 and val[1] in (None, ""):
                continue
            out[key] = val
        return out

    @classmethod
    async def list_device_service(
        cls,
        *,
        auth: AuthSchema,
        search: TerminalDeviceAdminQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        rows = await TerminalDeviceCRUD(auth).list(
            search=cls._build_search(search),
            order_by=order_by or [{"id": "desc"}],
        )
        return [
            TerminalDeviceAdminItemSchema.model_validate(row, from_attributes=True).model_dump(mode="json")
            for row in rows
        ]
