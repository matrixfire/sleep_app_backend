from datetime import datetime

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.message_manage.repositories.message_repository import (
    TerminalMessageCRUD,
)
from app.api.v1.module_ym_app_admin.message_manage.schemas.message_schema import (
    MessageCreateSchema,
    MessageOutSchema,
    MessageQueryParam,
    MessageUpdateSchema,
)
from app.core.exceptions import CustomException


class MessageManageService:
    """运营端：消息管理服务。"""

    @staticmethod
    def _build_search(search: MessageQueryParam | None) -> dict:
        if not search:
            return {}
        out: dict = {}
        for key in ("title", "publish_scope", "publish_status", "target_user_id"):
            val = getattr(search, key, None)
            if val is None:
                continue
            if isinstance(val, tuple) and len(val) >= 2 and val[1] in (None, ""):
                continue
            out[key] = val
        return out

    @staticmethod
    def _to_out(row) -> dict:
        return MessageOutSchema.model_validate(row, from_attributes=True).model_dump(mode="json")

    @classmethod
    async def create_message_service(cls, *, auth: AuthSchema, data: MessageCreateSchema) -> dict:
        row = await TerminalMessageCRUD(auth).create(data.model_dump())
        return cls._to_out(row)

    @classmethod
    async def update_message_service(
        cls, *, auth: AuthSchema, id: int, data: MessageUpdateSchema
    ) -> dict:
        crud = TerminalMessageCRUD(auth)
        row = await crud.get_by_id_crud(id)
        if not row:
            raise CustomException(msg="消息不存在")
        updated = await crud.update(id=id, data=data.model_dump(exclude_unset=True))
        return cls._to_out(updated)

    @classmethod
    async def list_message_service(
        cls,
        *,
        auth: AuthSchema,
        search: MessageQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        rows = await TerminalMessageCRUD(auth).get_list_crud(
            search=cls._build_search(search) or None,
            order_by=order_by,
        )
        return [cls._to_out(row) for row in rows]

    @classmethod
    async def publish_message_service(cls, *, auth: AuthSchema, id: int) -> dict:
        crud = TerminalMessageCRUD(auth)
        row = await crud.get_by_id_crud(id)
        if not row:
            raise CustomException(msg="消息不存在")
        if not (row.title or "").strip() or not (row.content or "").strip():
            raise CustomException(msg="发布前必须补全标题和正文")
        scope = (row.publish_scope or "").upper()
        if scope == "USER" and not row.target_user_id:
            raise CustomException(msg="定向消息发布前必须绑定目标用户")
        if scope == "ALL" and row.target_user_id is not None:
            raise CustomException(msg="全量消息不允许绑定目标用户")
        updated = await crud.update(
            id=id,
            data={"publish_status": 1, "published_time": datetime.now()},
        )
        return cls._to_out(updated)

    @classmethod
    async def offline_message_service(cls, *, auth: AuthSchema, id: int) -> dict:
        crud = TerminalMessageCRUD(auth)
        row = await crud.get_by_id_crud(id)
        if not row:
            raise CustomException(msg="消息不存在")
        updated = await crud.update(id=id, data={"publish_status": 2})
        return cls._to_out(updated)

    @classmethod
    async def delete_message_service(cls, *, auth: AuthSchema, id: int) -> None:
        crud = TerminalMessageCRUD(auth)
        row = await crud.get_by_id_crud(id)
        if not row:
            raise CustomException(msg="消息不存在")
        if int(getattr(row, "publish_status", 0)) == 1:
            raise CustomException(msg="已发布消息请先下线再删除")
        await crud.delete(ids=[id])
