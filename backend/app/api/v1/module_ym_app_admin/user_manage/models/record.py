"""用户业务记录模型模块"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserSleepRecordModel(ModelMixin):
    """用户睡眠记录表"""

    __tablename__: str = "user_sleep_record"
    __table_args__: dict[str, str] = {"comment": "用户睡眠记录"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    sleep_start: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        comment="开始时间",
    )
    sleep_end: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        default=None,
        nullable=True,
        comment="结束时间",
    )
    plan_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="预计时长 (秒)",
    )
    real_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="实际时长 (秒)",
    )
    bg_sound_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="背景声音 ID",
    )
    alarm_on: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="闹钟开关",
    )
    alarm_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="闹钟 ID",
    )
    light_music_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="轻唤醒音乐 ID",
    )
    volume: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="音量",
    )
    vibration_on: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="震动",
    )
    auto_play: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="自动播放",
    )
    score: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="睡眠评分",
    )


class UserNapRecordModel(ModelMixin):
    """用户小憩记录表"""

    __tablename__: str = "user_nap_record"
    __table_args__: dict[str, str] = {"comment": "用户小憩记录"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    nap_start: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        comment="开始时间",
    )
    nap_end: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        default=None,
        nullable=True,
        comment="结束时间",
    )
    plan_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="预计时长 (秒)",
    )
    real_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="实际时长 (秒)",
    )
    bg_sound_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="背景声音 ID",
    )
    alarm_on: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="闹钟开关",
    )
    alarm_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="闹钟 ID",
    )
    volume: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="音量",
    )
    vibration_on: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="震动",
    )
    auto_play: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="自动播放",
    )


class UserBreathRecordModel(ModelMixin):
    """用户呼吸训练记录表"""

    __tablename__: str = "user_breath_record"
    __table_args__: dict[str, str] = {"comment": "用户呼吸训练记录"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    breath_start: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        comment="开始时间",
    )
    breath_end: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        default=None,
        nullable=True,
        comment="结束时间",
    )
    plan_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="预计时长 (秒)",
    )
    real_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="实际时长 (秒)",
    )
    bg_sound_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="背景声音 ID",
    )
    is_breath_guide_on: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="是否开启呼吸引导：0 关闭 1 开启，默认开启",
    )
    vibration_on: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="震动",
    )


class UserFocusRecordModel(ModelMixin):
    """用户专注记录表"""

    __tablename__: str = "user_focus_record"
    __table_args__: dict[str, str] = {"comment": "用户专注记录"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    focus_start: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        comment="开始时间",
    )
    focus_end: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        default=None,
        nullable=True,
        comment="结束时间",
    )
    plan_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="预计时长 (秒)",
    )
    real_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="实际时长 (秒)",
    )
    focus_mode: Mapped[Optional[str]] = mapped_column(
        String(20),
        default=None,
        nullable=True,
        comment="模式",
    )
    bg_sound_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="背景声音 ID",
    )
    tomato_short_rest: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="短休息",
    )
    tomato_long_rest: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="长休息",
    )
    is_finished: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="是否完成",
    )


class UserFocusRecordTagModel(ModelMixin):
    """专注 - 标签关联表"""

    __tablename__: str = "user_focus_record_tag"
    __table_args__: dict[str, str] = {"comment": "专注标签关联表"}
    __loader_options__: list[str] = []

    focus_record_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="专注 ID",
    )
    tag_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="标签 ID",
    )


class UserMeditationRecordModel(ModelMixin):
    """用户冥想记录表"""

    __tablename__: str = "user_meditation_record"
    __table_args__: dict[str, str] = {"comment": "用户冥想记录"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    bg_sound_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="背景声音 ID",
    )
    bg_sound_audio_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="具体音频 ID",
    )
    meditation_start: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        comment="开始时间",
    )
    meditation_end: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        default=None,
        nullable=True,
        comment="结束时间",
    )
    plan_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="预计时长 (秒)",
    )
    real_duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="实际时长 (秒)",
    )
    is_finished: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="是否完成",
    )
