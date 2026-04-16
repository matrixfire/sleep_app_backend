from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserMessageModel(ModelMixin):
    """
    用户消息表
    """

    __tablename__: str = "user_message"
    __table_args__: dict[str, str] = {"comment": "用户消息表"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    username: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="用户名快照",
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(20),
        default=None,
        nullable=True,
        comment="接收手机号",
    )
    msg_type: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="1 站内 2 短信",
    )
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="内容",
    )
    send_status: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="发送状态：0 未发送 1 发送中 2 成功 3 失败",
    )
    read_status: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="读取状态：0 未读 1 已读",
    )
    read_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        default=None,
        nullable=True,
        comment="读取时间",
    )
    send_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        default=None,
        nullable=True,
        comment="发送时间",
    )
    feedback_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="关联留言 ID",
    )
    admin_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="管理员 ID",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )
