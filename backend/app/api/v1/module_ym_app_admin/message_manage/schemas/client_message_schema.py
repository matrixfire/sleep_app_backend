from datetime import datetime

from pydantic import BaseModel, Field


class TerminalMessageListItemSchema(BaseModel):
    id: int
    title: str
    content: str
    message_type: str | None = None
    published_time: datetime | None = None
    is_read: int = Field(default=0, description="0未读 1已读")


class TerminalMessageUnreadCountSchema(BaseModel):
    unread_count: int = Field(..., ge=0, description="未读数量")
