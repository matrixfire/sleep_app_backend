from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.schemas import (
    ContentSeriesCreate,
    ContentSeriesListResponse,
    ContentSeriesOut,
    ContentSeriesUpdate,
    UserWithPerms,
)
from app.services.content_admin import ContentAdminService
from db.session import get_db

router = APIRouter(prefix="/admin/content-series", tags=["admin-content-series"])


def get_svc(
    db: Session = Depends(get_db),
    current_user: UserWithPerms = Depends(get_current_user),
) -> ContentAdminService:
    return ContentAdminService(db=db, current_user=current_user)


@router.get("", response_model=ContentSeriesListResponse)
def list_series(
    page: int = 1,
    size: int = 20,
    type: str | None = None,
    svc: ContentAdminService = Depends(get_svc),
) -> ContentSeriesListResponse:
    return svc.list_series(page=page, size=size, type=type)


@router.post("", response_model=ContentSeriesOut, status_code=status.HTTP_201_CREATED)
def create_series(
    data: ContentSeriesCreate,
    svc: ContentAdminService = Depends(get_svc),
) -> ContentSeriesOut:
    return svc.create_series(data)


@router.put("/{series_id}", response_model=ContentSeriesOut)
def update_series(
    series_id: int,
    data: ContentSeriesUpdate,
    svc: ContentAdminService = Depends(get_svc),
) -> ContentSeriesOut:
    return svc.update_series(series_id=series_id, data=data)


@router.delete("/{series_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_series(
    series_id: int,
    svc: ContentAdminService = Depends(get_svc),
) -> Response:
    svc.delete_series(series_id=series_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

