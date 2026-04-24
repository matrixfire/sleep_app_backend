from datetime import datetime

from fastapi import Query
from pydantic import BaseModel, Field, model_validator

from app.common.enums import QueueEnum


class MessageCreateSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    content: str = Field(..., min_length=1)
    message_type: str | None = Field(default=None, max_length=32)
    publish_scope: str = Field(default="ALL", description="ALL/USER")
    target_user_id: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_scope(self):
        scope = (self.publish_scope or "").upper()
        if scope not in {"ALL", "USER"}:
            raise ValueError("publish_scope 仅支持 ALL 或 USER")
        if scope == "USER" and not self.target_user_id:
            raise ValueError("publish_scope=USER 时 target_user_id 必填")
        if scope == "ALL" and self.target_user_id is not None:
            raise ValueError("publish_scope=ALL 时 target_user_id 必须为空")
        self.publish_scope = scope
        return self


class MessageUpdateSchema(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    content: str | None = Field(default=None, min_length=1)
    message_type: str | None = Field(default=None, max_length=32)
    publish_scope: str | None = Field(default=None, description="ALL/USER")
    target_user_id: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_payload(self):
        if (
            self.title is None
            and self.content is None
            and self.message_type is None
            and self.publish_scope is None
            and self.target_user_id is None
        ):
            raise ValueError("至少提供一个可更新字段")

        if self.publish_scope is not None:
            scope = self.publish_scope.upper()
            if scope not in {"ALL", "USER"}:
                raise ValueError("publish_scope 仅支持 ALL 或 USER")
            if scope == "USER" and self.target_user_id is None:
                raise ValueError("publish_scope=USER 时 target_user_id 必填")
            if scope == "ALL" and self.target_user_id is not None:
                raise ValueError("publish_scope=ALL 时 target_user_id 必须为空")
            self.publish_scope = scope
        return self


class MessageOutSchema(BaseModel):
    id: int
    title: str
    content: str
    message_type: str | None = None
    publish_scope: str
    target_user_id: int | None = None
    publish_status: int
    published_time: datetime | None = None
    created_time: datetime
    updated_time: datetime


class MessageQueryParam:
    """运营端消息列表查询参数"""

    def __init__(
        self,
        title: str | None = Query(None, description="标题模糊"),
        publish_scope: str | None = Query(None, description="投放范围 ALL/USER"),
        publish_status: int | None = Query(None, description="发布状态 0草稿 1发布 2下线"),
        target_user_id: int | None = Query(None, description="定向用户ID"),
    ) -> None:
        self.title = (QueueEnum.like.value, title)
        self.publish_scope = (QueueEnum.eq.value, publish_scope.upper() if publish_scope else None)
        self.publish_status = (QueueEnum.eq.value, publish_status)
        self.target_user_id = (QueueEnum.eq.value, target_user_id)
