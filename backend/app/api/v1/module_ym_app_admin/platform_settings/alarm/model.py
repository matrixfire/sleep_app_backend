from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class AlarmModel(ModelMixin):
    """
    闹铃表
    """

    __tablename__: str = "alarm"
    __table_args__: dict[str, str] = {"comment": "闹铃表"}
    __loader_options__: list[str] = []

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="闹铃 ID",
    )
    alarm_type: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="1 闹铃 2 唤醒",
    )
    name: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="名称",
    )
    bg_image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="背景图",
    )
    duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="时长 (秒)",
    )
    sound_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("sound.id"),
        default=None,
        nullable=True,
        comment="声音 ID",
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
