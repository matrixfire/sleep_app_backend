from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class SystemSoundModel(ModelMixin):
    """
    系统声音表
    """

    __tablename__: str = "system_sound"
    __table_args__: dict[str, str] = {"comment": "系统声音表"}
    __loader_options__: list[str] = []

    sound_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="声音名称",
    )
    image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="图片",
    )
    duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="时长 (秒)",
    )
    source: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="1 声音库 2 上传",
    )
    is_enabled: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="0 禁用 1 启用",
    )
    remark: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="备注",
    )
    is_deleted: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="是否删除：0 否 1 是",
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
