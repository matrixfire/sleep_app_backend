from datetime import date

from sqlalchemy import BigInteger, Date, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class TerminalRecommendationModel(ModelMixin):
    """终端每日推荐管理表。"""

    __tablename__: str = "terminal_recommendation"
    __table_args__: dict[str, str] = {"comment": "终端每日推荐管理表"}
    __loader_options__: list[str] = []

    title: Mapped[str] = mapped_column(String(120), nullable=False, comment="标题（必填）")
    author: Mapped[str] = mapped_column(String(80), nullable=False, comment="作者（必填）")
    summary: Mapped[str] = mapped_column(Text, nullable=False, comment="简介（必填）")
    remark: Mapped[str | None] = mapped_column(String(500), default=None, nullable=True, comment="备注")
    background_image_url: Mapped[str | None] = mapped_column(
        String(255), default=None, nullable=True, comment="背景图URL（仅字符串）"
    )
    source_id: Mapped[int | None] = mapped_column(
        BigInteger, default=None, nullable=True, comment="采集数据ID（外部引用预留）"
    )

    start_date: Mapped[date] = mapped_column(Date, nullable=False, comment="生效开始日期")
    end_date: Mapped[date] = mapped_column(Date, nullable=False, comment="生效结束日期")
    repeat_mode: Mapped[int] = mapped_column(
        Integer, default=1, nullable=False, comment="重复模式：1每日重复 2隔1日重复"
    )
    status: Mapped[int] = mapped_column(Integer, default=1, nullable=False, comment="状态：1启用 0停用")
    sort_weight: Mapped[int] = mapped_column(
        Integer, default=100, nullable=False, comment="排序权重（次级排序）"
    )
