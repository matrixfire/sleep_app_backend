"""用户行为日志模型模块"""

from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class UserBrowseLogModel(ModelMixin):
    """用户浏览日志"""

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


class UserPlayLogModel(ModelMixin):
    """用户播放日志"""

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


class UserFavoriteLogModel(ModelMixin):
    """用户收藏日志"""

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


class UserShareLogModel(ModelMixin):
    """用户分享日志"""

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


class UserLoginLogModel(ModelMixin):
    """用户登录记录表"""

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
