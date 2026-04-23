from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class TerminalMeditationRecordCreateSchema(BaseModel):
    """终端冥想记录创建入参。"""

    meditation_start: datetime = Field(..., description="冥想开始时间")
    meditation_end: datetime = Field(..., description="冥想结束时间")
    plan_duration: int = Field(default=0, ge=0, le=86400, description="预计时长（秒）")
    real_duration: int | None = Field(default=None, ge=0, le=86400, description="实际时长（秒）")
    bg_sound_id: int | None = Field(default=None, ge=1, description="背景声音 ID")
    bg_sound_audio_id: int | None = Field(default=None, ge=1, description="音频 ID")
    is_finished: int = Field(default=0, description="是否完成：0否 1是")

    @field_validator("is_finished")
    @classmethod
    def finished_flag_ok(cls, v: int) -> int:
        if v not in (0, 1):
            raise ValueError("is_finished 仅支持 0 或 1")
        return v


class TerminalMeditationRecordOutSchema(BaseModel):
    """终端冥想记录出参。"""

    id: int = Field(..., description="记录 ID")
    user_id: int = Field(..., description="用户 ID")
    meditation_start: datetime = Field(..., description="冥想开始时间")
    meditation_end: datetime | None = Field(default=None, description="冥想结束时间")
    plan_duration: int = Field(default=0, description="预计时长（秒）")
    real_duration: int = Field(default=0, description="实际时长（秒）")
    bg_sound_id: int | None = Field(default=None, description="背景声音 ID")
    bg_sound_audio_id: int | None = Field(default=None, description="音频 ID")
    is_finished: int = Field(default=0, description="是否完成")
