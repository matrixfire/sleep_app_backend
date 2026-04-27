from datetime import datetime

from fastapi import Query
from pydantic import BaseModel, Field

from app.common.enums import QueueEnum
from app.api.v1.module_ym_app_admin.user_manage.schemas.resource_types import RESOURCE_TYPES

ALLOWED_ACTION_TYPES = {"BROWSE", "PLAY"}


class HistoryListItemSchema(BaseModel):
    resource_type: str
    resource_id: str
    resource_title: str | None = None
    resource_cover_url: str | None = None
    category_code: str | None = None
    last_action_type: str
    last_action_time: datetime
    last_play_progress: int | None = None
    last_play_duration: int | None = None


class HistoryListQueryParam:
    def __init__(
        self,
        action_type: str | None = Query(None, description="行为类型：browse/play"),
        resource_type: str | None = Query(None, description="资源类型"),
        category_code: str | None = Query(None, description="分类编码"),
    ) -> None:
        normalized_action = action_type.upper() if action_type else None
        if normalized_action:
            alias_map = {"BROWSE": "BROWSE", "PLAY": "PLAY"}
            normalized_action = alias_map.get(normalized_action)
            if normalized_action not in ALLOWED_ACTION_TYPES:
                raise ValueError("action_type 仅支持 browse/play")
        normalized_resource = resource_type.upper() if resource_type else None
        if normalized_resource and normalized_resource not in RESOURCE_TYPES:
            raise ValueError(f"resource_type 仅支持: {', '.join(sorted(RESOURCE_TYPES))}")
        self.action_type = (QueueEnum.eq.value, normalized_action)
        self.resource_type = (QueueEnum.eq.value, normalized_resource)
        self.category_code = (QueueEnum.eq.value, category_code)


class HistoryDeleteQueryParam:
    def __init__(
        self,
        action_type: str | None = Query(None, description="行为类型：browse/play"),
        resource_type: str | None = Query(None, description="资源类型"),
        resource_id: str | None = Query(None, max_length=64, description="资源ID"),
        delete_all: int = Query(0, ge=0, le=1, description="1=清空当前用户全部历史"),
    ) -> None:
        normalized_action = action_type.upper() if action_type else None
        if normalized_action:
            alias_map = {"BROWSE": "BROWSE", "PLAY": "PLAY"}
            normalized_action = alias_map.get(normalized_action)
            if normalized_action not in ALLOWED_ACTION_TYPES:
                raise ValueError("action_type 仅支持 browse/play")
        normalized_resource = resource_type.upper() if resource_type else None
        if normalized_resource and normalized_resource not in RESOURCE_TYPES:
            raise ValueError(f"resource_type 仅支持: {', '.join(sorted(RESOURCE_TYPES))}")
        self.action_type = normalized_action
        self.resource_type = normalized_resource
        self.resource_id = resource_id
        self.delete_all = int(delete_all)
