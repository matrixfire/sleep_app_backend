from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.record import UserFocusRecordModel
from app.core.base_crud import CRUDBase


class UserFocusRecordCRUD(CRUDBase[UserFocusRecordModel, dict, dict]):
    """专注记录 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserFocusRecordModel, auth=auth)

    async def create_record_crud(self, payload: dict) -> UserFocusRecordModel:
        return await self.create(payload)

    async def get_latest_by_user_id_crud(self, user_id: int) -> UserFocusRecordModel | None:
        rows = await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"focus_start": "desc"}, {"id": "desc"}],
        )
        if not rows:
            return None
        return rows[0]
