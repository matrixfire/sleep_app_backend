from app.api.v1.module_ym_app_admin.feedback_manage.repositories.feedback_repository import (
    TerminalFeedbackCRUD,
)
from app.api.v1.module_ym_app_admin.feedback_manage.schemas.client_schema import (
    TerminalFeedbackCreateSchema,
    TerminalFeedbackItemSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema


class TerminalFeedbackClientService:
    @classmethod
    async def create_feedback_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalFeedbackCreateSchema
    ) -> dict:
        row = await TerminalFeedbackCRUD(auth).create(
            {
                "user_id": int(auth.user.id),
                "content": data.content,
                "image_url": data.image_url,
                "status": "PENDING",
            }
        )
        return TerminalFeedbackItemSchema(
            id=row.id,
            content=row.content,
            image_url=row.image_url,
            feedback_status=row.status,
            created_time=row.created_time,
            resolved_time=row.resolved_time,
        ).model_dump(mode="json")

    @classmethod
    async def my_feedback_list_service(cls, *, auth: TerminalAuthSchema) -> list[dict]:
        rows = await TerminalFeedbackCRUD(auth).list_by_user_crud(user_id=int(auth.user.id))
        return [
            TerminalFeedbackItemSchema(
                id=row.id,
                content=row.content,
                image_url=row.image_url,
                feedback_status=row.status,
                created_time=row.created_time,
                resolved_time=row.resolved_time,
            ).model_dump(mode="json")
            for row in rows
        ]
