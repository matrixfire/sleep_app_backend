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
                "feedback_type": (data.feedback_type or "").upper() or None,
                "app_source_path": data.app_source_path,
                "device_info": data.device_info,
                "status": "UNREAD",
            }
        )
        return TerminalFeedbackItemSchema(
            id=row.id,
            content=row.content,
            image_url=row.image_url,
            feedback_type=row.feedback_type,
            app_source_path=row.app_source_path,
            device_info=row.device_info,
            feedback_status=row.status,
            reply_content=row.reply_content,
            created_time=row.created_time,
            resolved_time=row.resolved_time,
            replied_time=row.replied_time,
        ).model_dump(mode="json")

    @classmethod
    async def my_feedback_list_service(cls, *, auth: TerminalAuthSchema) -> list[dict]:
        rows = await TerminalFeedbackCRUD(auth).list_by_user_crud(user_id=int(auth.user.id))
        return [
            TerminalFeedbackItemSchema(
                id=row.id,
                content=row.content,
                image_url=row.image_url,
                feedback_type=row.feedback_type,
                app_source_path=row.app_source_path,
                device_info=row.device_info,
                feedback_status=row.status,
                reply_content=row.reply_content,
                created_time=row.created_time,
                resolved_time=row.resolved_time,
                replied_time=row.replied_time,
            ).model_dump(mode="json")
            for row in rows
        ]
