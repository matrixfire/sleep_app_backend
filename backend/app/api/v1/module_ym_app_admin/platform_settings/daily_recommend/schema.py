from datetime import date

from pydantic import BaseModel, Field


class DailyRecommendOutSchema(BaseModel):
    """终端每日推荐响应。"""

    title: str = Field(..., description="标题")
    content: str | None = Field(default=None, description="内容")
    image: str | None = Field(default=None, description="图片")
    author: str | None = Field(default=None, description="作者")
    source: str = Field(..., description="数据来源：db / dummy")
    is_dummy: bool = Field(default=False, description="是否为内置 dummy 回退数据")
    effect_date: date = Field(..., description="推荐所属日期")
