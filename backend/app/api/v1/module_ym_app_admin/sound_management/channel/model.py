from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class ChannelModel(ModelMixin):
    """
    频道表
    """

    __tablename__: str = "channel"
    __table_args__: dict[str, str] = {"comment": "频道表"}
    __loader_options__: list[str] = []

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="频道名称：睡眠、冥想、声音",
    )
    description: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="频道描述",
    )
    sort: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="排序",
    )
    is_enabled: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="是否启用",
    )
    is_deleted: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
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
