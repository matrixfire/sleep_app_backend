from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class TerminalDeviceModel(ModelMixin):
    """终端设备台账（V0.2 占位版）。"""

    __tablename__: str = "terminal_device"
    __table_args__: dict[str, str] = {"comment": "终端设备台账表"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="所属终端用户ID")
    device_sn: Mapped[str] = mapped_column(String(128), nullable=False, comment="设备序列号/MAC")
    device_type: Mapped[str] = mapped_column(String(64), nullable=False, comment="设备型号")
    status: Mapped[str] = mapped_column(
        String(16), default="OFFLINE", nullable=False, comment="设备状态：ONLINE/OFFLINE"
    )
    bind_time: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False, comment="绑定时间"
    )
