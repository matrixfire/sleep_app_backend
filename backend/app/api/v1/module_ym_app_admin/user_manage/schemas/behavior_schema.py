from datetime import datetime

from pydantic import BaseModel, Field


class TerminalFavoriteListItemSchema(BaseModel):
    """终端：我的收藏列表项。"""

    sound_id: int = Field(..., description="声音 ID")
    sound_name: str | None = Field(default=None, description="声音名")
    channel_name: str | None = Field(default=None, description="频道名")
    category_path: str | None = Field(default=None, description="分类路径")
    created_time: datetime = Field(..., description="最近一次收藏时间")


class TerminalPlayHistoryListItemSchema(BaseModel):
    """终端：播放历史列表项。"""

    sound_id: int = Field(..., description="声音 ID")
    sound_name: str | None = Field(default=None, description="声音名")
    channel_name: str | None = Field(default=None, description="频道名")
    category_path: str | None = Field(default=None, description="分类路径")
    progress: int | None = Field(default=None, description="播放进度（秒）")
    duration: int | None = Field(default=None, description="总时长（秒）")
    created_time: datetime = Field(..., description="行为时间")


class TerminalBrowseHistoryListItemSchema(BaseModel):
    """终端：浏览历史列表项。"""

    sound_id: int = Field(..., description="声音 ID")
    sound_name: str | None = Field(default=None, description="声音名")
    channel_name: str | None = Field(default=None, description="频道名")
    category_path: str | None = Field(default=None, description="分类路径")
    created_time: datetime = Field(..., description="行为时间")
