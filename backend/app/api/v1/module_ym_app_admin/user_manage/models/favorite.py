"""用户收藏模型模块"""

from sqlalchemy import Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserFavoriteModel(ModelMixin):
    """用户收藏表（当前有效收藏）"""

    __tablename__: str = "user_favorite"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "resource_type",
            "resource_id",
            name="uq_user_favorite_user_type_res",
        ),
        {"comment": "用户收藏表（当前有效收藏）"},
    )
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="兼容字段：声音 ID（V0.2后不再作为主键语义）",
    )
    resource_type: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        comment="资源类型",
    )
    resource_id: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        comment="资源ID",
    )
    resource_title: Mapped[str | None] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="资源标题快照",
    )
    resource_cover_url: Mapped[str | None] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="资源封面URL快照",
    )
