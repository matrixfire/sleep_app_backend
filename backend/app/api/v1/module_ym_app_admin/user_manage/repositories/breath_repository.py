from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.record import UserBreathRecordModel
from app.core.base_crud import CRUDBase


class UserBreathRecordCRUD(CRUDBase[UserBreathRecordModel, dict, dict]):
    """呼吸记录 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserBreathRecordModel, auth=auth)

    async def create_record_crud(self, payload: dict) -> UserBreathRecordModel:
        return await self.create(payload)

    async def get_latest_by_user_id_crud(self, user_id: int) -> UserBreathRecordModel | None:
        rows = await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"breath_start": "desc"}, {"id": "desc"}],
        )
        if not rows:
            return None
        return rows[0]
