from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class TerminalFeedbackModel(ModelMixin):
    """终端用户留言主表。"""

    __tablename__: str = "terminal_feedback"
    __table_args__: dict[str, str] = {"comment": "终端用户留言表"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="终端用户ID")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="留言正文")
    image_url: Mapped[str | None] = mapped_column(
        String(255), default=None, nullable=True, comment="图片URL（可选，仅字符串）"
    )
    status: Mapped[str] = mapped_column(
        String(16), default="PENDING", nullable=False, comment="状态：PENDING/RESOLVED"
    )
    resolved_by: Mapped[int | None] = mapped_column(
        Integer, default=None, nullable=True, comment="处理人（运营用户ID）"
    )
    resolved_time: Mapped[datetime | None] = mapped_column(
        DateTime, default=None, nullable=True, comment="处理时间"
    )
