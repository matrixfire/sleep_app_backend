from app.api.v1.module_ym_app_admin.message_manage.repositories.client_message_repository import (
    TerminalClientMessageRepository,
)
from app.api.v1.module_ym_app_admin.message_manage.schemas.client_message_schema import (
    TerminalMessageListItemSchema,
    TerminalMessageUnreadCountSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.core.exceptions import CustomException


class TerminalClientMessageService:
    """C端：我的消息消费服务。"""

    @classmethod
    async def list_message_service(cls, *, auth: TerminalAuthSchema) -> list[dict]:
        rows = await TerminalClientMessageRepository(auth).list_visible_messages()
        return [
            TerminalMessageListItemSchema(
                id=message.id,
                title=message.title,
                content=message.content,
                message_type=message.message_type,
                published_time=message.published_time,
                is_read=int(is_read or 0),
            ).model_dump(mode="json")
            for message, is_read in rows
        ]

    @classmethod
    async def mark_read_service(cls, *, auth: TerminalAuthSchema, message_id: int) -> None:
        repo = TerminalClientMessageRepository(auth)
        target = await repo.get_visible_message_by_id(message_id)
        if not target:
            raise CustomException(msg="消息不存在或无权限访问")
        await repo.mark_read(message_id=message_id)

    @classmethod
    async def unread_count_service(cls, *, auth: TerminalAuthSchema) -> dict:
        count = await TerminalClientMessageRepository(auth).count_unread()
        return TerminalMessageUnreadCountSchema(unread_count=count).model_dump(mode="json")
