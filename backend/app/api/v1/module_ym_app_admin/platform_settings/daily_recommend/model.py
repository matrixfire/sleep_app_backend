from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class DailyRecommendModel(ModelMixin):
    """
    每日推荐表
    """

    __tablename__: str = "daily_recommend"
    __table_args__: dict[str, str] = {"comment": "每日推荐表"}
    __loader_options__: list[str] = []

    title: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="标题",
    )
    content: Mapped[Optional[str]] = mapped_column(
        Text,
        default=None,
        nullable=True,
        comment="内容",
    )
    image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="图片",
    )
    author: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="作者",
    )
    effect_start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="生效开始日期",
    )
    effect_end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="生效结束日期",
    )
    status: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="状态：1 正常 2 异常",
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
