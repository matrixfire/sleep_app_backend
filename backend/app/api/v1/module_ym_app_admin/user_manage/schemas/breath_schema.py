from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class TerminalBreathRecordCreateSchema(BaseModel):
    """终端呼吸记录创建入参。"""

    breath_start: datetime = Field(..., description="呼吸开始时间")
    breath_end: datetime = Field(..., description="呼吸结束时间")
    plan_duration: int = Field(default=0, ge=0, le=86400, description="预计时长（秒）")
    real_duration: int | None = Field(default=None, ge=0, le=86400, description="实际时长（秒）")
    bg_sound_id: int | None = Field(default=None, ge=1, description="背景声音 ID")
    is_breath_guide_on: int = Field(default=1, description="呼吸引导开关：0关 1开")
    vibration_on: int = Field(default=0, description="震动开关：0关 1开")

    @field_validator("is_breath_guide_on", "vibration_on")
    @classmethod
    def switch_flag_ok(cls, v: int) -> int:
        if v not in (0, 1):
            raise ValueError("开关字段仅支持 0 或 1")
        return v


class TerminalBreathRecordOutSchema(BaseModel):
    """终端呼吸记录出参。"""

    id: int = Field(..., description="记录 ID")
    user_id: int = Field(..., description="用户 ID")
    breath_start: datetime = Field(..., description="呼吸开始时间")
    breath_end: datetime | None = Field(default=None, description="呼吸结束时间")
    plan_duration: int = Field(default=0, description="预计时长（秒）")
    real_duration: int = Field(default=0, description="实际时长（秒）")
    bg_sound_id: int | None = Field(default=None, description="背景声音 ID")
    is_breath_guide_on: int = Field(default=1, description="呼吸引导开关")
    vibration_on: int = Field(default=0, description="震动开关")
