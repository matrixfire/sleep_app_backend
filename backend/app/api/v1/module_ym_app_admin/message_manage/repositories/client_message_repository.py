from collections.abc import Sequence

from sqlalchemy import and_, func, or_, select

from app.api.v1.module_ym_app_admin.message_manage.models.message import (
    TerminalMessageModel,
    TerminalMessageReadLogModel,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema


class TerminalClientMessageRepository:
    """C端消息查询与已读写入。"""

    def __init__(self, auth: TerminalAuthSchema) -> None:
        self.auth = auth
        self.db = auth.db

    def _visible_conditions(self):
        user_id = int(self.auth.user.id)
        return [
            TerminalMessageModel.is_deleted == 0,
            TerminalMessageModel.publish_status == 1,
            or_(
                TerminalMessageModel.publish_scope == "ALL",
                and_(
                    TerminalMessageModel.publish_scope == "USER",
                    TerminalMessageModel.target_user_id == user_id,
                ),
            ),
        ]

    async def list_visible_messages(self) -> Sequence[tuple[TerminalMessageModel, int]]:
        user_id = int(self.auth.user.id)
        read_subquery = (
            select(
                TerminalMessageReadLogModel.message_id,
                func.max(TerminalMessageReadLogModel.is_read).label("is_read"),
            )
            .where(
                TerminalMessageReadLogModel.user_id == user_id,
                TerminalMessageReadLogModel.is_deleted == 0,
            )
            .group_by(TerminalMessageReadLogModel.message_id)
            .subquery()
        )

        stmt = (
            select(
                TerminalMessageModel,
                func.coalesce(read_subquery.c.is_read, 0).label("is_read"),
            )
            .outerjoin(read_subquery, read_subquery.c.message_id == TerminalMessageModel.id)
            .where(*self._visible_conditions())
            .order_by(TerminalMessageModel.published_time.desc(), TerminalMessageModel.id.desc())
        )
        result = await self.db.execute(stmt)
        return result.all()

    async def get_visible_message_by_id(self, message_id: int) -> TerminalMessageModel | None:
        stmt = select(TerminalMessageModel).where(
            TerminalMessageModel.id == message_id,
            *self._visible_conditions(),
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def mark_read(self, message_id: int) -> None:
        user_id = int(self.auth.user.id)
        stmt = select(TerminalMessageReadLogModel).where(
            TerminalMessageReadLogModel.message_id == message_id,
            TerminalMessageReadLogModel.user_id == user_id,
            TerminalMessageReadLogModel.is_deleted == 0,
        )
        result = await self.db.execute(stmt)
        row = result.scalars().first()
        if row:
            row.is_read = 1
            await self.db.flush()
            return
        self.db.add(
            TerminalMessageReadLogModel(
                message_id=message_id,
                user_id=user_id,
                is_read=1,
            )
        )
        await self.db.flush()

    async def count_unread(self) -> int:
        user_id = int(self.auth.user.id)
        read_subquery = (
            select(TerminalMessageReadLogModel.message_id)
            .where(
                TerminalMessageReadLogModel.user_id == user_id,
                TerminalMessageReadLogModel.is_deleted == 0,
                TerminalMessageReadLogModel.is_read == 1,
            )
            .subquery()
        )
        stmt = select(func.count(TerminalMessageModel.id)).where(
            *self._visible_conditions(),
            ~TerminalMessageModel.id.in_(select(read_subquery.c.message_id)),
        )
        result = await self.db.execute(stmt)
        return int(result.scalar() or 0)
