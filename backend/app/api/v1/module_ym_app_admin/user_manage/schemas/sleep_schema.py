from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class TerminalSleepRecordCreateSchema(BaseModel):
    """终端睡眠记录创建入参。"""

    sleep_start: datetime = Field(..., description="睡眠开始时间")
    sleep_end: datetime = Field(..., description="睡眠结束时间")
    plan_duration: int = Field(default=0, ge=0, le=86400, description="预计时长（秒）")
    real_duration: int | None = Field(default=None, ge=0, le=86400, description="实际时长（秒）")
    bg_sound_id: int | None = Field(default=None, ge=1, description="背景声音 ID")
    alarm_on: int = Field(default=0, description="闹钟开关：0关 1开")
    alarm_id: int | None = Field(default=None, ge=1, description="闹钟声音 ID")
    light_music_id: int | None = Field(default=None, ge=1, description="轻唤醒音乐 ID")
    volume: int = Field(default=0, ge=0, le=100, description="音量 0-100")
    vibration_on: int = Field(default=0, description="震动开关：0关 1开")
    auto_play: int = Field(default=0, description="自动播放：0关 1开")
    score: int | None = Field(default=None, ge=0, le=100, description="睡眠评分 0-100")

    @field_validator("alarm_on", "vibration_on", "auto_play")
    @classmethod
    def switch_flag_ok(cls, v: int) -> int:
        if v not in (0, 1):
            raise ValueError("开关字段仅支持 0 或 1")
        return v


class TerminalSleepRecordOutSchema(BaseModel):
    """终端睡眠记录出参。"""

    id: int = Field(..., description="记录 ID")
    user_id: int = Field(..., description="用户 ID")
    sleep_start: datetime = Field(..., description="睡眠开始时间")
    sleep_end: datetime | None = Field(default=None, description="睡眠结束时间")
    plan_duration: int = Field(default=0, description="预计时长（秒）")
    real_duration: int = Field(default=0, description="实际时长（秒）")
    bg_sound_id: int | None = Field(default=None, description="背景声音 ID")
    alarm_on: int = Field(default=0, description="闹钟开关")
    alarm_id: int | None = Field(default=None, description="闹钟声音 ID")
    light_music_id: int | None = Field(default=None, description="轻唤醒音乐 ID")
    volume: int = Field(default=0, description="音量")
    vibration_on: int = Field(default=0, description="震动开关")
    auto_play: int = Field(default=0, description="自动播放")
    score: int | None = Field(default=None, description="睡眠评分")
