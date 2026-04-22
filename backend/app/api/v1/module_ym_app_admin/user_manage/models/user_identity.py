from sqlalchemy import Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class TerminalUserIdentityModel(ModelMixin):
    """终端用户多渠道身份映射。"""

    __tablename__: str = "terminal_user_identity"
    __table_args__ = (
        UniqueConstraint("provider", "provider_uid", name="uq_terminal_user_identity_provider_uid"),
        {"comment": "终端用户身份映射表"},
    )
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
        comment="terminal_user.id",
    )
    provider: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        comment="身份提供方，如 wechat_mini / sms / apple",
    )
    provider_uid: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        comment="提供方唯一用户标识",
    )
    union_id: Mapped[str | None] = mapped_column(
        String(128),
        default=None,
        nullable=True,
        comment="跨应用联合身份标识（可选）",
    )
