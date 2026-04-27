from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class TerminalMixItemInSchema(BaseModel):
    """混音声音项入参。"""

    sound_id: int = Field(..., ge=1, description="声音 ID")
    volume: int = Field(default=50, ge=0, le=100, description="音量 0-100")
    pan: int = Field(default=0, ge=-100, le=100, description="声道平衡 -100(左) ~ 100(右)")


class TerminalMixCreateSchema(BaseModel):
    """创建混音入参。"""

    mix_name: str = Field(..., min_length=1, max_length=100, description="混音名称")
    bg_image: str | None = Field(default=None, max_length=255, description="背景图 URL")
    items: list[TerminalMixItemInSchema] = Field(
        ..., min_length=1, max_length=20, description="混音声音项"
    )

    @model_validator(mode="after")
    def unique_sound_ids(self):
        sound_ids = [x.sound_id for x in self.items]
        if len(sound_ids) != len(set(sound_ids)):
            raise ValueError("items.sound_id 不能重复")
        return self


class TerminalMixUpdateSchema(BaseModel):
    """更新混音入参。"""

    mix_name: str | None = Field(default=None, min_length=1, max_length=100, description="混音名称")
    bg_image: str | None = Field(default=None, max_length=255, description="背景图 URL")
    items: list[TerminalMixItemInSchema] | None = Field(
        default=None, min_length=1, max_length=20, description="混音声音项"
    )

    @model_validator(mode="after")
    def valid_payload(self):
        if self.mix_name is None and self.bg_image is None and self.items is None:
            raise ValueError("至少提供一个可更新字段")
        if self.items is not None:
            sound_ids = [x.sound_id for x in self.items]
            if len(sound_ids) != len(set(sound_ids)):
                raise ValueError("items.sound_id 不能重复")
        return self


class TerminalMixItemOutSchema(BaseModel):
    """混音声音项出参。"""

    sound_id: int
    volume: int
    pan: int


class TerminalMixOutSchema(BaseModel):
    """终端混音详情出参。"""

    id: int
    mix_name: str
    bg_image: str | None = None
    user_id: int
    items: list[TerminalMixItemOutSchema]
    is_favorite: bool = False
    created_time: datetime
    updated_time: datetime


class TerminalMixListItemSchema(BaseModel):
    """终端混音列表项出参。"""

    id: int
    mix_name: str
    bg_image: str | None = None
    item_count: int = 0
    created_time: datetime
    updated_time: datetime


class TerminalMixListOutSchema(BaseModel):
    """终端混音列表分页出参。"""

    items: list[TerminalMixListItemSchema] = Field(default_factory=list)
    total: int = Field(default=0, ge=0)
    page_no: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1)
    has_next: bool = Field(default=False)
