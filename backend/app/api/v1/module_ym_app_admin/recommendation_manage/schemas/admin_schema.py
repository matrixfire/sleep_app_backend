from datetime import date, datetime

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.common.enums import QueueEnum


class RecommendationCreateSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(..., min_length=1, max_length=120, description="标题")
    author: str = Field(..., min_length=1, max_length=80, description="作者")
    summary: str = Field(..., min_length=1, max_length=500, description="简介")
    remark: str | None = Field(default=None, max_length=500, description="备注")
    background_image_url: str | None = Field(
        default=None, max_length=255, description="背景图URL（仅字符串）"
    )
    source_id: int | None = Field(default=None, ge=1, description="采集数据ID")
    start_date: date = Field(..., description="生效开始日期")
    end_date: date = Field(..., description="生效结束日期")
    repeat_mode: int = Field(default=1, description="重复模式：1每日重复 2隔1日重复")
    status: int = Field(default=1, description="状态：1启用 0停用")
    sort_weight: int = Field(default=100, ge=0, le=9999, description="排序权重")

    @model_validator(mode="after")
    def validate_payload(self):
        if self.start_date > self.end_date:
            raise ValueError("start_date 不能晚于 end_date")
        if self.repeat_mode not in (1, 2):
            raise ValueError("repeat_mode 仅支持 1 或 2")
        if self.status not in (0, 1):
            raise ValueError("status 仅支持 0 或 1")
        return self


class RecommendationUpdateSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=120, description="标题")
    author: str | None = Field(default=None, min_length=1, max_length=80, description="作者")
    summary: str | None = Field(default=None, min_length=1, max_length=500, description="简介")
    remark: str | None = Field(default=None, max_length=500, description="备注")
    background_image_url: str | None = Field(
        default=None, max_length=255, description="背景图URL（仅字符串）"
    )
    source_id: int | None = Field(default=None, ge=1, description="采集数据ID")
    start_date: date | None = Field(default=None, description="生效开始日期")
    end_date: date | None = Field(default=None, description="生效结束日期")
    repeat_mode: int | None = Field(default=None, description="重复模式：1每日重复 2隔1日重复")
    status: int | None = Field(default=None, description="状态：1启用 0停用")
    sort_weight: int | None = Field(default=None, ge=0, le=9999, description="排序权重")

    @model_validator(mode="after")
    def validate_payload(self):
        if (
            self.title is None
            and self.author is None
            and self.summary is None
            and self.remark is None
            and self.background_image_url is None
            and self.source_id is None
            and self.start_date is None
            and self.end_date is None
            and self.repeat_mode is None
            and self.status is None
            and self.sort_weight is None
        ):
            raise ValueError("至少提供一个可更新字段")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date 不能晚于 end_date")
        if self.repeat_mode is not None and self.repeat_mode not in (1, 2):
            raise ValueError("repeat_mode 仅支持 1 或 2")
        if self.status is not None and self.status not in (0, 1):
            raise ValueError("status 仅支持 0 或 1")
        return self


class RecommendationOutSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    summary: str
    remark: str | None = None
    background_image_url: str | None = None
    source_id: int | None = None
    start_date: date
    end_date: date
    repeat_mode: int
    status: int
    sort_weight: int
    created_time: datetime
    updated_time: datetime


class RecommendationQueryParam:
    """运营端推荐列表查询参数"""

    def __init__(
        self,
        title: str | None = Query(None, description="标题模糊"),
        author: str | None = Query(None, description="作者模糊"),
        status: int | None = Query(None, description="状态：1启用 0停用"),
        repeat_mode: int | None = Query(None, description="重复模式：1每日重复 2隔1日重复"),
        source_id: int | None = Query(None, description="采集数据ID"),
        date_from: date | None = Query(None, description="筛选日期起点（与生效区间交集）"),
        date_to: date | None = Query(None, description="筛选日期终点（与生效区间交集）"),
    ) -> None:
        self.title = (QueueEnum.like.value, title)
        self.author = (QueueEnum.like.value, author)
        self.status = (QueueEnum.eq.value, status)
        self.repeat_mode = (QueueEnum.eq.value, repeat_mode)
        self.source_id = (QueueEnum.eq.value, source_id)
        self.date_from = date_from
        self.date_to = date_to
