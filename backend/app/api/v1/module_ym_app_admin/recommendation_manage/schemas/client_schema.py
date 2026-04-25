from datetime import date

from pydantic import BaseModel, Field


class RecommendationTodayOutSchema(BaseModel):
    id: int = Field(..., description="推荐ID")
    title: str = Field(..., description="标题")
    author: str = Field(..., description="作者")
    summary: str = Field(..., description="简介")
    background_image_url: str | None = Field(default=None, description="背景图URL")
    source_id: int | None = Field(default=None, description="采集数据ID")
    effect_date: date = Field(..., description="命中日期")
