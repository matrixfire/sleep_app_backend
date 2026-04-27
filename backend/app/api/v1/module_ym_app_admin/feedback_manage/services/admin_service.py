from datetime import datetime

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.feedback_manage.repositories.feedback_repository import (
    TerminalFeedbackCRUD,
)
from app.api.v1.module_ym_app_admin.feedback_manage.schemas.admin_schema import (
    TerminalFeedbackAdminItemSchema,
    TerminalFeedbackAdminQueryParam,
    TerminalFeedbackReplySchema,
)
from app.api.v1.module_ym_app_admin.message_manage.schemas.message_schema import (
    MessageCreateSchema,
)
from app.api.v1.module_ym_app_admin.message_manage.services.message_service import (
    MessageManageService,
)
from app.core.exceptions import CustomException


class TerminalFeedbackAdminService:
    @staticmethod
    def _build_search(search: TerminalFeedbackAdminQueryParam | None) -> dict:
        if not search:
            return {}
        out: dict = {}
        for key in ("status", "user_id", "content", "feedback_type"):
            val = getattr(search, key, None)
            if isinstance(val, tuple) and len(val) >= 2 and val[1] in (None, ""):
                continue
            out[key] = val
        return out

    @classmethod
    async def list_feedback_service(
        cls,
        *,
        auth: AuthSchema,
        search: TerminalFeedbackAdminQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        rows = await TerminalFeedbackCRUD(auth).list(
            search=cls._build_search(search) or None,
            order_by=order_by or [{"id": "desc"}],
        )
        return [
            TerminalFeedbackAdminItemSchema(
                id=row.id,
                user_id=row.user_id,
                content=row.content,
                image_url=row.image_url,
                feedback_type=row.feedback_type,
                app_source_path=row.app_source_path,
                device_info=row.device_info,
                feedback_status=row.status,
                reply_content=row.reply_content,
                resolved_by=row.resolved_by,
                resolved_time=row.resolved_time,
                replied_by=row.replied_by,
                replied_time=row.replied_time,
                created_time=row.created_time,
            ).model_dump(mode="json")
            for row in rows
        ]

    @classmethod
    async def read_feedback_service(cls, *, auth: AuthSchema, id: int) -> dict:
        crud = TerminalFeedbackCRUD(auth)
        row = await crud.get_by_id_crud(id=id)
        if not row:
            raise CustomException(msg="留言不存在")
        if row.status == "UNREAD":
            row = await crud.update(
                id=id,
                data={
                    "status": "READ",
                    "resolved_by": int(auth.user.id),
                    "resolved_time": datetime.now(),
                },
            )
        return TerminalFeedbackAdminItemSchema(
            id=row.id,
            user_id=row.user_id,
            content=row.content,
            image_url=row.image_url,
            feedback_type=row.feedback_type,
            app_source_path=row.app_source_path,
            device_info=row.device_info,
            feedback_status=row.status,
            reply_content=row.reply_content,
            resolved_by=row.resolved_by,
            resolved_time=row.resolved_time,
            replied_by=row.replied_by,
            replied_time=row.replied_time,
            created_time=row.created_time,
        ).model_dump(mode="json")

    @classmethod
    async def reply_feedback_service(
        cls, *, auth: AuthSchema, id: int, data: TerminalFeedbackReplySchema
    ) -> dict:
        crud = TerminalFeedbackCRUD(auth)
        row = await crud.get_by_id_crud(id=id)
        if not row:
            raise CustomException(msg="留言不存在")
        if row.status == "REPLIED":
            raise CustomException(msg="该留言已回复，不允许重复回复")

        now = datetime.now()
        row = await crud.update(
            id=id,
            data={
                "status": "REPLIED",
                "reply_content": data.reply_content,
                "replied_by": int(auth.user.id),
                "replied_time": now,
                # 兼容历史字段，保留已处理语义
                "resolved_by": int(auth.user.id),
                "resolved_time": now,
            },
        )
        message = await MessageManageService.create_message_service(
            auth=auth,
            data=MessageCreateSchema(
                title="您的反馈已回复",
                content=f"您提交的留言已获回复：{data.reply_content}",
                message_type="FEEDBACK_REPLY",
                publish_scope="USER",
                target_user_id=row.user_id,
            ),
        )
        await MessageManageService.publish_message_service(auth=auth, id=int(message["id"]))
        return TerminalFeedbackAdminItemSchema(
            id=row.id,
            user_id=row.user_id,
            content=row.content,
            image_url=row.image_url,
            feedback_type=row.feedback_type,
            app_source_path=row.app_source_path,
            device_info=row.device_info,
            feedback_status=row.status,
            reply_content=row.reply_content,
            resolved_by=row.resolved_by,
            resolved_time=row.resolved_time,
            replied_by=row.replied_by,
            replied_time=row.replied_time,
            created_time=row.created_time,
        ).model_dump(mode="json")
