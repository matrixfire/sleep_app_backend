from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserFeedbackModel(ModelMixin):
    """
    用户留言反馈表
    """

    __tablename__: str = "user_feedback"
    __table_args__: dict[str, str] = {"comment": "用户留言反馈表"}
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
        comment="手机号快照",
    )
    feedback_type: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="1 功能 2BUG 3 建议",
    )
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="内容",
    )
    image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="单张图片",
    )
    source_path: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="来源页面",
    )
    device_info: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="设备系统版本",
    )
    read_status: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="0 未读 1 已读",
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
