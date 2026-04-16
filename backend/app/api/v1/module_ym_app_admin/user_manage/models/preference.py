"""用户偏好设置模型模块"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserPreferenceModel(ModelMixin):
    """用户偏好设置表"""

    __tablename__: str = "user_preference"
    __table_args__: dict[str, str] = {"comment": "用户偏好设置表"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    pref_sound_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="偏好声音 ID，关联 system_sound 表",
    )

    # 功能总开关
    is_sleep_on: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="睡眠开启：默认开启",
    )
    is_nap_on: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="小憩开启：默认开启",
    )
    is_focus_on: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="专注开启：默认开启",
    )
    is_breath_on: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="呼吸开启：默认开启",
    )
    is_meditation_on: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="冥想开启：默认开启",
    )
    is_mix_play_on: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="与其他音乐同时播放：默认开启",
    )

    # 睡眠模块
    sleep_volume: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="睡眠音量 0-100",
    )
    sleep_alarm_url: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="睡眠闹铃音频地址",
    )
    sleep_alarm_bg: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="睡眠闹铃背景图",
    )
    sleep_wake_url: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="睡眠唤醒音频地址",
    )
    sleep_wake_bg: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="睡眠唤醒背景图",
    )
    sleep_sound_url: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="睡眠声音 URL",
    )
    sleep_sound_bg: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="睡眠声音背景图",
    )
    is_sleep_vibrate_on: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="睡眠震动开启",
    )
    is_sleep_auto_play: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="睡眠自动播放",
    )

    # 小憩模块
    nap_volume: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="小憩音量 0-100",
    )
    nap_alarm_url: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="小憩闹铃音频地址",
    )
    nap_alarm_bg: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="小憩闹铃背景图",
    )
    nap_sound_url: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="小憩声音 URL",
    )
    nap_sound_bg: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="小憩声音背景图",
    )
    is_nap_vibrate_on: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="小憩震动开启",
    )
    is_nap_auto_play: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="小憩自动播放",
    )

    # 专注模块
    focus_duration: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="专注时长（分钟）",
    )
    focus_tag_ids: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="专注标签 ID，多个英文逗号分隔",
    )
    focus_mode: Mapped[Optional[str]] = mapped_column(
        String(32),
        default=None,
        nullable=True,
        comment="专注模式",
    )
    focus_music_url: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="专注音乐 URL",
    )
    focus_music_bg: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="专注音乐背景图",
    )
    tomato_short_rest: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="番茄短休息时长（分钟）",
    )
    tomato_long_rest: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="番茄长休息时长（分钟）",
    )

    # 呼吸模块
    breath_duration: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="呼吸法时长（分钟）",
    )
    is_breath_sound_on: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="呼吸声音是否开启",
    )
    is_breath_vibrate_on: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="呼吸震动是否开启",
    )
    breath_sound_url: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="呼吸声音地址",
    )
    breath_sound_bg: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="呼吸声音背景图",
    )
