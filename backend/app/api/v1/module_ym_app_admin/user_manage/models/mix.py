"""用户混音模型模块"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Integer, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserMixModel(ModelMixin):
    """用户混音主表"""

    __tablename__: str = "user_mix"
    __table_args__: dict[str, str] = {"comment": "用户混音主表"}
    __loader_options__: list[str] = []

    mix_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="名称",
    )
    bg_image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="背景图",
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )


class UserMixItemModel(ModelMixin):
    """混音详情表"""

    __tablename__: str = "user_mix_item"
    __table_args__: dict[str, str] = {"comment": "混音声音明细表"}
    __loader_options__: list[str] = []

    mix_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="混音 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    volume: Mapped[int] = mapped_column(
        Integer,
        default=50,
        nullable=True,
        comment="音量 0-100，默认 50",
    )
    pan: Mapped[int] = mapped_column(
        SmallInteger,
        default=0,
        nullable=False,
        comment="声道平衡 -100(左) ~ 100(右), 0居中",
    )
