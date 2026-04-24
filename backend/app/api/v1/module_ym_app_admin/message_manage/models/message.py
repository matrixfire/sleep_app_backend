from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class TerminalMessageModel(ModelMixin):
    """消息管理：消息主表。"""

    __tablename__: str = "terminal_message"
    __table_args__: dict[str, str] = {"comment": "终端消息主表"}
    __loader_options__: list[str] = []

    title: Mapped[str] = mapped_column(String(120), nullable=False, comment="消息标题")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="消息正文")
    message_type: Mapped[str | None] = mapped_column(
        String(32), default=None, nullable=True, comment="消息类型（预留）"
    )
    publish_scope: Mapped[str] = mapped_column(
        String(16), default="ALL", nullable=False, comment="投放范围：ALL/USER"
    )
    target_user_id: Mapped[int | None] = mapped_column(
        Integer, default=None, nullable=True, comment="定向用户ID（scope=USER时必填）"
    )
    publish_status: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False, comment="发布状态：0草稿 1已发布 2已下线"
    )
    published_time: Mapped[datetime | None] = mapped_column(
        DateTime, default=None, nullable=True, comment="发布时间"
    )


class TerminalMessageReadLogModel(ModelMixin):
    """消息管理：终端用户已读记录。"""

    __tablename__: str = "terminal_message_read_log"
    __table_args__ = (
        UniqueConstraint("message_id", "user_id", name="uq_terminal_message_user_read"),
        {"comment": "终端消息已读记录"},
    )
    __loader_options__: list[str] = []

    message_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="消息ID")
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="终端用户ID")
    is_read: Mapped[int] = mapped_column(Integer, default=1, nullable=False, comment="是否已读：0否1是")
    read_time: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False, comment="已读时间"
    )
