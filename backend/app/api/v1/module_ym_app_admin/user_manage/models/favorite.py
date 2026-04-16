"""用户收藏模型模块"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserFavoriteModel(ModelMixin):
    """用户收藏表（当前有效收藏）"""

    __tablename__: str = "user_favorite"
    __table_args__: dict[str, str] = {"comment": "用户收藏表（当前有效收藏）"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    status: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="状态：1 已收藏 0 取消收藏",
    )
