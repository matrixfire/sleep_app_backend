from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.schemas import ContentCreate, ContentListResponse, ContentOut, ContentUpdate, UserWithPerms
from app.services.content_admin import ContentAdminService
from db.session import get_db

router = APIRouter(prefix="/admin/contents", tags=["admin-content"])


def get_svc(
    db: Session = Depends(get_db),
    current_user: UserWithPerms = Depends(get_current_user),
) -> ContentAdminService:
    return ContentAdminService(db=db, current_user=current_user)


@router.get("", response_model=ContentListResponse)
def list_content(
    page: int = 1,
    size: int = 20,
    type: str | None = None,
    series_id: int | None = None,
    svc: ContentAdminService = Depends(get_svc),
) -> ContentListResponse:
    return svc.list_content(page=page, size=size, type=type, series_id=series_id)


@router.post("", response_model=ContentOut, status_code=status.HTTP_201_CREATED)
def create_content(
    data: ContentCreate,
    svc: ContentAdminService = Depends(get_svc),
) -> ContentOut:
    return svc.create_content(data)


@router.put("/{content_id}", response_model=ContentOut)
def update_content(
    content_id: int,
    data: ContentUpdate,
    svc: ContentAdminService = Depends(get_svc),
) -> ContentOut:
    return svc.update_content(content_id=content_id, data=data)


@router.delete("/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_content(
    content_id: int,
    svc: ContentAdminService = Depends(get_svc),
) -> Response:
    svc.delete_content(content_id=content_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

