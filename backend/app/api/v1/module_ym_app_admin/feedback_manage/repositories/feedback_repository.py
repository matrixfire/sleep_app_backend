from collections.abc import Sequence

from pydantic import BaseModel
from sqlalchemy import select

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.feedback_manage.models.feedback import TerminalFeedbackModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.base_crud import CRUDBase


class TerminalFeedbackCRUD(CRUDBase[TerminalFeedbackModel, BaseModel, BaseModel]):
    def __init__(self, auth: AuthSchema | TerminalAuthSchema) -> None:
        super().__init__(model=TerminalFeedbackModel, auth=auth)

    async def get_by_id_crud(self, id: int) -> TerminalFeedbackModel | None:
        return await self.get(id=id, preload=[])

    async def list_by_user_crud(self, user_id: int) -> Sequence[TerminalFeedbackModel]:
        stmt = (
            select(TerminalFeedbackModel)
            .where(TerminalFeedbackModel.user_id == user_id, TerminalFeedbackModel.is_deleted == 0)
            .order_by(TerminalFeedbackModel.id.desc())
        )
        result = await self.auth.db.execute(stmt)
        return result.scalars().all()
