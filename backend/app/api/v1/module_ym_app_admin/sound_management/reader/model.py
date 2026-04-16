from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class ReaderModel(ModelMixin):
    """
    朗读者信息表
    """

    __tablename__: str = "reader"
    __table_args__: dict[str, str] = {"comment": "朗读者信息表"}
    __loader_options__: list[str] = []

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="朗读者姓名",
    )
    gender: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="0 未知 1 男 2 女",
    )
    language_type: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="语言类型：中文，英文，日文 逗号分隔",
    )
    intro: Mapped[Optional[str]] = mapped_column(
        Text,
        default=None,
        nullable=True,
        comment="朗读者简介",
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
