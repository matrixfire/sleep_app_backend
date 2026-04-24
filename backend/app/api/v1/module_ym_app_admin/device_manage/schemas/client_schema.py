from datetime import datetime

from pydantic import BaseModel, Field


class TerminalDeviceBindSchema(BaseModel):
    device_sn: str = Field(..., min_length=1, max_length=128, description="设备序列号/MAC")
    device_type: str = Field(..., min_length=1, max_length=64, description="设备型号")
    status: str = Field(default="OFFLINE", max_length=16, description="设备状态")


class TerminalDeviceUnbindSchema(BaseModel):
    device_id: int = Field(..., ge=1, description="设备ID")


class TerminalDeviceItemSchema(BaseModel):
    id: int
    user_id: int
    device_sn: str
    device_type: str
    status: str
    bind_time: datetime
