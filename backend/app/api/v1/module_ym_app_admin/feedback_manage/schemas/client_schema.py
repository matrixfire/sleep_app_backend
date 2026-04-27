from datetime import datetime

from pydantic import BaseModel, Field


class TerminalFeedbackCreateSchema(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000, description="留言正文")
    image_url: str | None = Field(
        default=None, max_length=255, description="图片URL（可选，仅字符串，不做上传处理）"
    )
    feedback_type: str | None = Field(
        default=None,
        max_length=32,
        description="反馈类型：PRODUCT_FUNCTION/BUG/SUGGESTION",
    )
    app_source_path: str | None = Field(default=None, max_length=255, description="APP页面来源路径")
    device_info: str | None = Field(default=None, max_length=255, description="设备与系统信息")


class TerminalFeedbackItemSchema(BaseModel):
    id: int
    content: str
    image_url: str | None = None
    feedback_type: str | None = None
    app_source_path: str | None = None
    device_info: str | None = None
    feedback_status: str
    reply_content: str | None = None
    created_time: datetime
    resolved_time: datetime | None = None
    replied_time: datetime | None = None
