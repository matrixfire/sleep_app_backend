from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserBrowseLogModel(ModelMixin):
    """
    用户浏览日志
    """

    __tablename__: str = "user_browse_log"
    __table_args__: dict[str, str] = {"comment": "用户浏览历史"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    nickname: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="昵称",
    )
    username: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="姓名",
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(20),
        default=None,
        nullable=True,
        comment="手机号",
    )
    gender: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="性别",
    )
    sound_name: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="声音名",
    )
    channel_name: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="频道",
    )
    category_path: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="分类路径",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserPlayLogModel(ModelMixin):
    """
    用户播放日志
    """

    __tablename__: str = "user_play_log"
    __table_args__: dict[str, str] = {"comment": "用户播放历史"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    audio_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="音频 ID",
    )
    nickname: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="昵称",
    )
    username: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="姓名",
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(20),
        default=None,
        nullable=True,
        comment="手机号",
    )
    gender: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="性别",
    )
    sound_name: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="声音名",
    )
    channel_name: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="频道",
    )
    category_path: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="分类路径",
    )
    progress: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="播放进度 (秒)",
    )
    duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="总时长 (秒)",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserFavoriteLogModel(ModelMixin):
    """
    用户收藏日志
    """

    __tablename__: str = "user_favorite_log"
    __table_args__: dict[str, str] = {"comment": "用户收藏历史（行为日志）"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    nickname: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="昵称",
    )
    username: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="姓名",
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(20),
        default=None,
        nullable=True,
        comment="手机号",
    )
    gender: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="性别",
    )
    sound_name: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="声音名",
    )
    channel_name: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="频道",
    )
    category_path: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="分类路径",
    )
    action: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="1 收藏 2 取消",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserFavoriteModel(ModelMixin):
    """
    用户收藏表
    """

    __tablename__: str = "user_favorite"
    __table_args__: dict[str, str] = {"comment": "用户收藏表（当前有效收藏）"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    status: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="状态：1 已收藏 0 取消收藏",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserShareLogModel(ModelMixin):
    """
    用户分享日志
    """

    __tablename__: str = "user_share_log"
    __table_args__: dict[str, str] = {"comment": "用户分享历史"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    nickname: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="昵称",
    )
    username: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="姓名",
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(20),
        default=None,
        nullable=True,
        comment="手机号",
    )
    gender: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="性别",
    )
    sound_name: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="声音名",
    )
    channel_name: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="频道",
    )
    category_path: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="分类路径",
    )
    share_type: Mapped[Optional[str]] = mapped_column(
        String(20),
        default=None,
        nullable=True,
        comment="分享类型",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserSleepRecordModel(ModelMixin):
    """
    用户睡眠记录表
    """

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
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserNapRecordModel(ModelMixin):
    """
    用户小憩记录表
    """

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
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserBreathRecordModel(ModelMixin):
    """
    用户呼吸训练记录表
    """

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
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserFocusRecordModel(ModelMixin):
    """
    用户专注记录表
    """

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
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserFocusRecordTagModel(ModelMixin):
    """
    专注 - 标签关联表
    """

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
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserMeditationRecordModel(ModelMixin):
    """
    用户冥想记录表
    """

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
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserPreferenceModel(ModelMixin):
    """
    用户偏好设置表
    """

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

    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserMixModel(ModelMixin):
    """
    用户混音主表
    """

    __tablename__: str = "user_mix"
    __table_args__: dict[str, str] = {"comment": "用户混音主表"}
    __loader_options__: list[str] = []

    mix_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="名称",
    )
    bg_image: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="背景图",
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    is_deleted: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="是否删除：0 否 1 是",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserMixItemModel(ModelMixin):
    """
    混音详情表
    """

    __tablename__: str = "user_mix_item"
    __table_args__: dict[str, str] = {"comment": "混音声音明细表"}
    __loader_options__: list[str] = []

    mix_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="混音 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="声音 ID",
    )
    volume: Mapped[int] = mapped_column(
        Integer,
        default=50,
        nullable=True,
        comment="音量 0-100，默认 50",
    )
    is_deleted: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="是否删除：0 否 1 是",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=True,
        comment="更新时间",
    )


class UserLoginLogModel(ModelMixin):
    """
    用户登录记录表
    """

    __tablename__: str = "user_login_log"
    __table_args__: dict[str, str] = {"comment": "用户登录记录表"}
    __loader_options__: list[str] = []

    user_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="用户 ID",
    )
    username: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="用户名",
    )
    nickname: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="昵称",
    )
    session_id: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="会话 session",
    )
    login_type: Mapped[Optional[str]] = mapped_column(
        String(20),
        default=None,
        nullable=True,
        comment="登录类型：app/小程序",
    )
    ip_address: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="IP 地址",
    )
    login_location: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="登录位置",
    )
    os_info: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="操作系统",
    )
    login_time: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        comment="登录时间",
    )
    create_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=True,
        comment="创建时间",
    )
