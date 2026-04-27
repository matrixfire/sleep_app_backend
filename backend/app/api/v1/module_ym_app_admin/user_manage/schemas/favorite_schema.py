from datetime import datetime

from fastapi import Query
from pydantic import BaseModel, Field, field_validator

from app.common.enums import QueueEnum
from app.api.v1.module_ym_app_admin.user_manage.schemas.resource_types import RESOURCE_TYPES


class FavoriteCreateSchema(BaseModel):
    resource_type: str = Field(..., description="资源类型")
    resource_id: str = Field(..., min_length=1, max_length=64, description="资源ID")
    resource_title: str | None = Field(default=None, max_length=255, description="资源标题快照")
    resource_cover_url: str | None = Field(default=None, max_length=255, description="资源封面URL快照")

    @field_validator("resource_type")
    @classmethod
    def validate_resource_type(cls, v: str) -> str:
        upper = (v or "").upper()
        if upper not in RESOURCE_TYPES:
            raise ValueError(f"resource_type 仅支持: {', '.join(sorted(RESOURCE_TYPES))}")
        return upper


class FavoriteOutSchema(BaseModel):
    id: int
    user_id: int
    resource_type: str
    resource_id: str
    resource_title: str | None = None
    resource_cover_url: str | None = None
    created_time: datetime


class FavoriteListItemSchema(BaseModel):
    resource_type: str
    resource_id: str
    resource_title: str | None = None
    resource_cover_url: str | None = None
    created_time: datetime


class FavoriteDeleteQueryParam:
    def __init__(
        self,
        resource_type: str = Query(..., description="资源类型"),
        resource_id: str = Query(..., min_length=1, max_length=64, description="资源ID"),
    ) -> None:
        normalized_type = (resource_type or "").upper()
        if normalized_type not in RESOURCE_TYPES:
            raise ValueError(f"resource_type 仅支持: {', '.join(sorted(RESOURCE_TYPES))}")
        self.resource_type = normalized_type
        self.resource_id = resource_id


class FavoriteListQueryParam:
    def __init__(
        self,
        resource_type: str | None = Query(None, description="资源类型筛选"),
    ) -> None:
        normalized_type = resource_type.upper() if resource_type else None
        if normalized_type and normalized_type not in RESOURCE_TYPES:
            raise ValueError(f"resource_type 仅支持: {', '.join(sorted(RESOURCE_TYPES))}")
        self.resource_type = (QueueEnum.eq.value, normalized_type)
