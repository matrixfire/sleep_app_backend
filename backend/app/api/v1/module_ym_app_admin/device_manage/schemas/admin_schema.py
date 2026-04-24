from datetime import datetime

from fastapi import Query
from pydantic import BaseModel

from app.common.enums import QueueEnum


class TerminalDeviceAdminItemSchema(BaseModel):
    id: int
    user_id: int
    device_sn: str
    device_type: str
    status: str
    bind_time: datetime


class TerminalDeviceAdminQueryParam:
    def __init__(
        self,
        user_id: int | None = Query(None, description="终端用户ID"),
        device_sn: str | None = Query(None, description="设备序列号"),
        device_type: str | None = Query(None, description="设备型号"),
        status: str | None = Query(None, description="设备状态"),
    ) -> None:
        self.user_id = (QueueEnum.eq.value, user_id)
        self.device_sn = (QueueEnum.like.value, device_sn)
        self.device_type = (QueueEnum.like.value, device_type)
        self.status = (QueueEnum.eq.value, status)
