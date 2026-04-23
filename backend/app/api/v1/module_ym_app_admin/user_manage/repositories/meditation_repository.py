from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.record import UserMeditationRecordModel
from app.core.base_crud import CRUDBase


class UserMeditationRecordCRUD(CRUDBase[UserMeditationRecordModel, dict, dict]):
    """冥想记录 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserMeditationRecordModel, auth=auth)

    async def create_record_crud(self, payload: dict) -> UserMeditationRecordModel:
        return await self.create(payload)

    async def get_latest_by_user_id_crud(self, user_id: int) -> UserMeditationRecordModel | None:
        rows = await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"meditation_start": "desc"}, {"id": "desc"}],
        )
        if not rows:
            return None
        return rows[0]
