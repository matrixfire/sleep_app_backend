from datetime import datetime

from fastapi import Query
from pydantic import BaseModel, Field

from app.common.enums import QueueEnum


class TerminalFeedbackAdminItemSchema(BaseModel):
    id: int
    user_id: int
    content: str
    image_url: str | None = None
    feedback_type: str | None = None
    app_source_path: str | None = None
    device_info: str | None = None
    feedback_status: str
    reply_content: str | None = None
    resolved_by: int | None = None
    resolved_time: datetime | None = None
    replied_by: int | None = None
    replied_time: datetime | None = None
    created_time: datetime


class TerminalFeedbackReplySchema(BaseModel):
    reply_content: str = Field(..., min_length=1, max_length=2000, description="回复内容")


class TerminalFeedbackAdminQueryParam:
    def __init__(
        self,
        status: str | None = Query(None, alias="feedback_status", description="状态：UNREAD/READ/REPLIED"),
        user_id: int | None = Query(None, description="终端用户ID"),
        feedback_type: str | None = Query(None, description="反馈类型"),
        keyword: str | None = Query(None, description="正文关键字"),
    ) -> None:
        self.status = (QueueEnum.eq.value, status.upper() if status else None)
        self.user_id = (QueueEnum.eq.value, user_id)
        self.feedback_type = (QueueEnum.eq.value, feedback_type.upper() if feedback_type else None)
        self.content = (QueueEnum.like.value, keyword)
