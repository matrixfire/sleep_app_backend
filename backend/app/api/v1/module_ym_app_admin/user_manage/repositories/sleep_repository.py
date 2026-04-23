from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.record import UserSleepRecordModel
from app.core.base_crud import CRUDBase


class UserSleepRecordCRUD(CRUDBase[UserSleepRecordModel, dict, dict]):
    """睡眠记录 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserSleepRecordModel, auth=auth)

    async def create_record_crud(self, payload: dict) -> UserSleepRecordModel:
        return await self.create(payload)

    async def get_latest_by_user_id_crud(self, user_id: int) -> UserSleepRecordModel | None:
        rows = await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"sleep_start": "desc"}, {"id": "desc"}],
        )
        if not rows:
            return None
        return rows[0]
