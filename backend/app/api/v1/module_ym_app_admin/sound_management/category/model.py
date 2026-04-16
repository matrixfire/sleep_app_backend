from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class CategoryModel(ModelMixin):
    """
    树形分类表
    """

    __tablename__: str = "category"
    __table_args__: dict[str, str] = {"comment": "树形分类表"}
    __loader_options__: list[str] = []

    channel_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="所属频道 ID",
    )
    parent_id: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="父分类 ID，0=顶级",
    )
    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="分类名称",
    )
    level: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="层级 1/2/3",
    )
    level_path: Mapped[str] = mapped_column(
        String(255),
        default="",
        nullable=False,
        comment="全路径 1,2,3",
    )
    sort: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="同级排序",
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
