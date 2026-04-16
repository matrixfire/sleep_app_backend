from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class TagModel(ModelMixin):
    """
    通用标签表
    """

    __tablename__: str = "tag"
    __table_args__: dict[str, str] = {"comment": "通用标签表"}
    __loader_options__: list[str] = []

    tag_type: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        comment="标签类型：sleep、nap、focus、breath、meditation",
    )
    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="标签名称",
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
        comment="是否启用：0 禁用 1 启用",
    )
    remark: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="备注",
    )
    tag_image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="标签图片",
    )
    tag_bg_image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="标签背景图",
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
