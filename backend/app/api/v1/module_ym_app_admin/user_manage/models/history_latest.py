from datetime import datetime

from sqlalchemy import DateTime, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserHistoryLatestModel(ModelMixin):
    """用户历史聚合快照（用于高频历史列表查询）。"""

    __tablename__: str = "user_history_latest"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "resource_type",
            "resource_id",
            name="uq_user_history_latest_user_type_res",
        ),
        {"comment": "用户历史聚合快照表"},
    )
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="用户ID")
    resource_type: Mapped[str] = mapped_column(String(32), nullable=False, comment="资源类型")
    resource_id: Mapped[str] = mapped_column(String(64), nullable=False, comment="资源ID")
    resource_title: Mapped[str | None] = mapped_column(
        String(255), default=None, nullable=True, comment="资源标题快照"
    )
    resource_cover_url: Mapped[str | None] = mapped_column(
        String(255), default=None, nullable=True, comment="资源封面URL快照"
    )
    category_code: Mapped[str | None] = mapped_column(
        String(64), default=None, nullable=True, comment="分类编码"
    )
    last_action_type: Mapped[str] = mapped_column(
        String(16), nullable=False, comment="最后行为类型：BROWSE/PLAY"
    )
    last_action_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="最后行为时间")
    last_play_progress: Mapped[int | None] = mapped_column(
        Integer, default=None, nullable=True, comment="最后播放进度（秒）"
    )
    last_play_duration: Mapped[int | None] = mapped_column(
        Integer, default=None, nullable=True, comment="最后播放总时长（秒）"
    )
