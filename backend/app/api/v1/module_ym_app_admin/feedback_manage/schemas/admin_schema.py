from datetime import datetime

from fastapi import Query
from pydantic import BaseModel, Field, model_validator

from app.common.enums import QueueEnum


class TerminalFeedbackAdminItemSchema(BaseModel):
    id: int
    user_id: int
    content: str
    image_url: str | None = None
    feedback_status: str
    resolved_by: int | None = None
    resolved_time: datetime | None = None
    created_time: datetime


class TerminalFeedbackResolveSchema(BaseModel):
    feedback_status: str = Field(..., description="仅支持 RESOLVED")

    @model_validator(mode="after")
    def check_status(self):
        if (self.feedback_status or "").upper() != "RESOLVED":
            raise ValueError("仅支持更新为 RESOLVED")
        self.feedback_status = "RESOLVED"
        return self


class TerminalFeedbackAdminQueryParam:
    def __init__(
        self,
        status: str | None = Query(None, alias="feedback_status", description="状态：PENDING/RESOLVED"),
        user_id: int | None = Query(None, description="终端用户ID"),
        keyword: str | None = Query(None, description="正文关键字"),
    ) -> None:
        self.status = (QueueEnum.eq.value, status.upper() if status else None)
        self.user_id = (QueueEnum.eq.value, user_id)
        self.content = (QueueEnum.like.value, keyword)
