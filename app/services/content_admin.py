from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app import crud
from app.schemas import (
    AudioAssetCreate,
    AudioAssetListResponse,
    AudioAssetOut,
    AudioAssetUpdate,
    ContentCreate,
    ContentListResponse,
    ContentOut,
    ContentSeriesCreate,
    ContentSeriesListResponse,
    ContentSeriesOut,
    ContentSeriesUpdate,
    ContentUpdate,
    UserWithPerms,
)

PERM_AUDIO_READ = "audio:read"
PERM_AUDIO_CREATE = "audio:create"
PERM_AUDIO_UPDATE = "audio:update"
PERM_AUDIO_DELETE = "audio:delete"


def _ensure_permission(user: UserWithPerms, perm_code: str) -> None:
    if perm_code not in user.permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Missing permission: {perm_code}",
        )


class ContentAdminService:
    """Admin service for managing Content/Series/Assets (RBAC protected)."""

    def __init__(self, db: Session, current_user: UserWithPerms):
        self.db = db
        self.current_user = current_user

    # ---- Audio assets ----
    def list_audio_assets(self, page: int, size: int) -> AudioAssetListResponse:
        _ensure_permission(self.current_user, PERM_AUDIO_READ)
        total, items = crud.list_audio_assets(self.db, page=page, size=size)
        return AudioAssetListResponse(total=total, items=[AudioAssetOut.model_validate(x) for x in items])

    def create_audio_asset(self, data: AudioAssetCreate) -> AudioAssetOut:
        _ensure_permission(self.current_user, PERM_AUDIO_CREATE)
        from app.models import AudioAsset

        obj = AudioAsset(
            url=str(data.url),
            duration_seconds=data.duration_seconds,
            format=data.format,
            file_size=data.file_size,
        )
        obj = crud.create_audio_asset(self.db, obj)
        return AudioAssetOut.model_validate(obj)

    # ---- Content series ----
    def list_series(self, page: int, size: int, type: str | None = None) -> ContentSeriesListResponse:
        _ensure_permission(self.current_user, PERM_AUDIO_READ)
        total, items = crud.list_content_series(self.db, page=page, size=size, type=type)
        return ContentSeriesListResponse(total=total, items=[ContentSeriesOut.model_validate(x) for x in items])

    def create_series(self, data: ContentSeriesCreate) -> ContentSeriesOut:
        _ensure_permission(self.current_user, PERM_AUDIO_CREATE)
        from app.models import ContentSeries

        obj = ContentSeries(
            type=data.type,
            title=data.title,
            description=data.description,
            cover_url=data.cover_url,
            total_episodes=data.total_episodes,
        )
        obj = crud.create_content_series(self.db, obj)
        return ContentSeriesOut.model_validate(obj)

    def update_series(self, series_id: int, data: ContentSeriesUpdate) -> ContentSeriesOut:
        _ensure_permission(self.current_user, PERM_AUDIO_UPDATE)
        obj = crud.get_content_series(self.db, series_id)
        if obj is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Series not found")
        if data.type is not None:
            obj.type = data.type
        if data.title is not None:
            obj.title = data.title
        if data.description is not None:
            obj.description = data.description
        if data.cover_url is not None:
            obj.cover_url = data.cover_url
        if data.total_episodes is not None:
            obj.total_episodes = data.total_episodes
        obj = crud.update_content_series(self.db, obj)
        return ContentSeriesOut.model_validate(obj)

    def delete_series(self, series_id: int) -> None:
        _ensure_permission(self.current_user, PERM_AUDIO_DELETE)
        obj = crud.get_content_series(self.db, series_id)
        if obj is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Series not found")
        crud.delete_content_series(self.db, obj)

    # ---- Content ----
    def list_content(self, page: int, size: int, type: str | None = None, series_id: int | None = None) -> ContentListResponse:
        _ensure_permission(self.current_user, PERM_AUDIO_READ)
        total, items = crud.list_content(self.db, page=page, size=size, type=type, series_id=series_id)
        return ContentListResponse(
            total=total,
            items=[
                ContentOut.model_validate(
                    {
                        "id": x.id,
                        "type": x.type,
                        "title": x.title,
                        "series_id": x.series_id,
                        "audio_asset_id": x.audio_asset_id,
                        "metadata": x.meta,
                    }
                )
                for x in items
            ],
        )

    def create_content(self, data: ContentCreate) -> ContentOut:
        _ensure_permission(self.current_user, PERM_AUDIO_CREATE)
        from app.models import Content

        obj = Content(
            series_id=data.series_id,
            type=data.type,
            title=data.title,
            audio_asset_id=data.audio_asset_id,
            meta=data.meta,
        )
        obj = crud.create_content(self.db, obj)
        return ContentOut.model_validate(
            {
                "id": obj.id,
                "type": obj.type,
                "title": obj.title,
                "series_id": obj.series_id,
                "audio_asset_id": obj.audio_asset_id,
                "metadata": obj.meta,
            }
        )

    def update_content(self, content_id: int, data: ContentUpdate) -> ContentOut:
        _ensure_permission(self.current_user, PERM_AUDIO_UPDATE)
        obj = crud.get_content(self.db, content_id)
        if obj is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content not found")
        if data.type is not None:
            obj.type = data.type
        if data.title is not None:
            obj.title = data.title
        if data.series_id is not None:
            obj.series_id = data.series_id
        if data.audio_asset_id is not None:
            obj.audio_asset_id = data.audio_asset_id
        if data.meta is not None:
            obj.meta = data.meta
        obj = crud.update_content(self.db, obj)
        return ContentOut.model_validate(
            {
                "id": obj.id,
                "type": obj.type,
                "title": obj.title,
                "series_id": obj.series_id,
                "audio_asset_id": obj.audio_asset_id,
                "metadata": obj.meta,
            }
        )

    def delete_content(self, content_id: int) -> None:
        _ensure_permission(self.current_user, PERM_AUDIO_DELETE)
        obj = crud.get_content(self.db, content_id)
        if obj is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Content not found")
        crud.delete_content(self.db, obj)

