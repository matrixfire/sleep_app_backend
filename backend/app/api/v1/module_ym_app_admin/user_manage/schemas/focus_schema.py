from datetime import datetime

from pydantic import BaseModel, Field


class TerminalFocusRecordCreateSchema(BaseModel):
    """终端专注记录创建入参。"""

    focus_start: datetime = Field(..., description="专注开始时间")
    focus_end: datetime = Field(..., description="专注结束时间")
    plan_duration: int = Field(default=0, ge=0, le=86400, description="预计时长（秒）")
    real_duration: int | None = Field(default=None, ge=0, le=86400, description="实际时长（秒）")
    focus_mode: str | None = Field(default=None, max_length=20, description="专注模式")
    bg_sound_id: int | None = Field(default=None, ge=1, description="背景声音 ID")
    tomato_short_rest: int = Field(default=0, ge=0, le=3600, description="番茄短休息（秒）")
    tomato_long_rest: int = Field(default=0, ge=0, le=3600, description="番茄长休息（秒）")
    is_finished: int = Field(default=0, description="是否完成：0否 1是")


class TerminalFocusRecordOutSchema(BaseModel):
    """终端专注记录出参。"""

    id: int = Field(..., description="记录 ID")
    user_id: int = Field(..., description="用户 ID")
    focus_start: datetime = Field(..., description="专注开始时间")
    focus_end: datetime | None = Field(default=None, description="专注结束时间")
    plan_duration: int = Field(default=0, description="预计时长（秒）")
    real_duration: int = Field(default=0, description="实际时长（秒）")
    focus_mode: str | None = Field(default=None, description="专注模式")
    bg_sound_id: int | None = Field(default=None, description="背景声音 ID")
    tomato_short_rest: int = Field(default=0, description="番茄短休息（秒）")
    tomato_long_rest: int = Field(default=0, description="番茄长休息（秒）")
    is_finished: int = Field(default=0, description="是否完成")
