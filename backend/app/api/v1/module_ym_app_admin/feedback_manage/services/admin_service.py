from datetime import datetime

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.feedback_manage.repositories.feedback_repository import (
    TerminalFeedbackCRUD,
)
from app.api.v1.module_ym_app_admin.feedback_manage.schemas.admin_schema import (
    TerminalFeedbackAdminItemSchema,
    TerminalFeedbackAdminQueryParam,
)
from app.core.exceptions import CustomException


class TerminalFeedbackAdminService:
    @staticmethod
    def _build_search(search: TerminalFeedbackAdminQueryParam | None) -> dict:
        if not search:
            return {}
        out: dict = {}
        for key in ("status", "user_id", "content"):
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
                feedback_status=row.status,
                resolved_by=row.resolved_by,
                resolved_time=row.resolved_time,
                created_time=row.created_time,
            ).model_dump(mode="json")
            for row in rows
        ]

    @classmethod
    async def resolve_feedback_service(cls, *, auth: AuthSchema, id: int) -> dict:
        crud = TerminalFeedbackCRUD(auth)
        row = await crud.get_by_id_crud(id=id)
        if not row:
            raise CustomException(msg="留言不存在")
        if row.status != "RESOLVED":
            row = await crud.update(
                id=id,
                data={
                    "status": "RESOLVED",
                    "resolved_by": int(auth.user.id),
                    "resolved_time": datetime.now(),
                },
            )
        return TerminalFeedbackAdminItemSchema(
            id=row.id,
            user_id=row.user_id,
            content=row.content,
            image_url=row.image_url,
            feedback_status=row.status,
            resolved_by=row.resolved_by,
            resolved_time=row.resolved_time,
            created_time=row.created_time,
        ).model_dump(mode="json")
