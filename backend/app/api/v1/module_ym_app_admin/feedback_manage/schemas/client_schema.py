from datetime import datetime

from pydantic import BaseModel, Field


class TerminalFeedbackCreateSchema(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000, description="留言正文")
    image_url: str | None = Field(
        default=None, max_length=255, description="图片URL（可选，仅字符串，不做上传处理）"
    )


class TerminalFeedbackItemSchema(BaseModel):
    id: int
    content: str
    image_url: str | None = None
    feedback_status: str
    created_time: datetime
    resolved_time: datetime | None = None
