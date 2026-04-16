from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import ModelMixin


class SoundModel(ModelMixin):
    """
    声音主表（合集）
    """

    __tablename__: str = "sound"
    __table_args__: dict[str, str] = {"comment": "声音主表（合集）"}
    __loader_options__: list[str] = []

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="声音 ID",
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="声音标题",
    )
    channel_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="所属频道 ID",
    )
    channel_name: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="频道名称（冗余）",
    )
    category_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="分类 ID",
    )
    category_path: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="分类全路径",
    )
    sort: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="排序",
    )
    is_online: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=True,
        comment="0 下架 1 上架",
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


class SoundAudioModel(ModelMixin):
    """
    声音音频明细表
    """

    __tablename__: str = "sound_audio"
    __table_args__: dict[str, str] = {"comment": "声音音频明细表"}
    __loader_options__: list[str] = []

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="音频 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("sound.id"),
        nullable=False,
        comment="所属声音 ID",
    )
    name: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="音频名称",
    )
    chapter: Mapped[Optional[int]] = mapped_column(
        Integer,
        default=None,
        nullable=True,
        comment="章节序号",
    )
    duration: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=True,
        comment="时长 (秒)",
    )
    audio_url: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="音频地址",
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


class SoundAudioReaderModel(ModelMixin):
    """
    音频朗读者信息表
    """

    __tablename__: str = "sound_audio_reader"
    __table_args__: dict[str, str] = {"comment": "音频朗读者信息表"}
    __loader_options__: list[str] = []

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="ID",
    )
    sound_audio_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("sound_audio.id"),
        nullable=False,
        comment="音频 ID",
    )
    reader_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="朗读者姓名",
    )
    language_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="语言类型：中文/英文/日文",
    )
    intro: Mapped[Optional[str]] = mapped_column(
        Text,
        default=None,
        nullable=True,
        comment="朗读者简介",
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


class SoundTagModel(ModelMixin):
    """
    声音标签关联表
    """

    __tablename__: str = "sound_tag"
    __table_args__: dict[str, str] = {"comment": "声音标签关联表"}
    __loader_options__: list[str] = []

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="关联 ID",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("sound.id"),
        nullable=False,
        comment="声音 ID",
    )
    tag_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("tag.id"),
        nullable=False,
        comment="标签 ID",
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


class SoundOperateLogModel(ModelMixin):
    """
    声音操作审计日志表
    """

    __tablename__: str = "sound_operate_log"
    __table_args__: dict[str, str] = {"comment": "声音操作审计日志"}
    __loader_options__: list[str] = []

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="日志 ID",
    )
    admin_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="管理员 ID",
    )
    admin_name: Mapped[Optional[str]] = mapped_column(
        String(50),
        default=None,
        nullable=True,
        comment="管理员名称",
    )
    sound_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("sound.id"),
        nullable=False,
        comment="声音 ID",
    )
    sound_name: Mapped[Optional[str]] = mapped_column(
        String(100),
        default=None,
        nullable=True,
        comment="声音名称",
    )
    operate_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="操作类型",
    )
    operate_desc: Mapped[Optional[str]] = mapped_column(
        String(255),
        default=None,
        nullable=True,
        comment="操作描述",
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
