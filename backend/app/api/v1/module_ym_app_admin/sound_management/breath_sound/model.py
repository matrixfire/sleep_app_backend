from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import ModelMixin


class BreathSoundModel(ModelMixin):
    """
    呼吸法声音表
    """

    __tablename__: str = "breath_sound"
    __table_args__: dict[str, str] = {"comment": "呼吸法声音表"}
    __loader_options__: list[str] = []

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="呼吸法 ID",
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="名称",
    )
    image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="封面",
    )
    duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="时长 (秒)",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    is_enabled: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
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


class BreathSoundTagModel(ModelMixin):
    """
    呼吸法 - 标签关联表
    """

    __tablename__: str = "breath_sound_tag"
    __table_args__: dict[str, str] = {"comment": "呼吸法标签关联表"}
    __loader_options__: list[str] = []

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="关联 ID",
    )
    breath_sound_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("breath_sound.id"),
        nullable=False,
        comment="呼吸法 ID",
    )
    tag_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("tag.id"),
        nullable=False,
        comment="标签 ID",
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
