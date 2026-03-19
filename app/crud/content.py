from __future__ import annotations

from typing import Any, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AudioAsset, Content


def get_content(db: Session, content_id: int) -> Content | None:
    return db.get(Content, content_id)


def list_content(
    db: Session,
    page: int,
    size: int,
    type: str | None = None,
    series_id: int | None = None,
) -> Tuple[int, list[Content]]:
    if page < 1:
        page = 1
    if size < 1:
        size = 10
    base = select(Content)
    count_base = select(func.count()).select_from(Content)
    if type:
        base = base.where(Content.type == type)
        count_base = count_base.where(Content.type == type)
    if series_id is not None:
        base = base.where(Content.series_id == series_id)
        count_base = count_base.where(Content.series_id == series_id)
    total = db.execute(count_base).scalar_one()
    items = (
        db.execute(
            base.order_by(Content.id.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        .scalars()
        .all()
    )
    return total, items


def list_contents_for_app(
    db: Session,
    page: int,
    size: int,
    type: str | None = None,
    series_id: int | None = None,
    scene_tags: str | None = None,
) -> Tuple[int, list[dict[str, Any]]]:
    """List content with joined AudioAsset for app; returns dicts suitable for AppContentOut."""
    if page < 1:
        page = 1
    if size < 1:
        size = 10
    base = select(Content, AudioAsset).join(
        AudioAsset, AudioAsset.id == Content.audio_asset_id
    )
    count_base = select(func.count()).select_from(Content)
    if type:
        base = base.where(Content.type == type)
        count_base = count_base.where(Content.type == type)
    if series_id is not None:
        base = base.where(Content.series_id == series_id)
        count_base = count_base.where(Content.series_id == series_id)
    total = db.execute(count_base).scalar_one()
    rows = (
        db.execute(
            base.order_by(Content.id.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        .all()
    )
    tags: list[str] = []
    if scene_tags:
        tags = [t.strip() for t in scene_tags.split(",") if t.strip()]
    items: list[dict[str, Any]] = []
    for content, asset in rows:
        meta = content.meta or {}
        scene_val = meta.get("scene_tags")
        if tags:
            hay = scene_val or ""
            if not all(tag in hay for tag in tags):
                continue
        items.append(
            {
                "id": content.id,
                "type": content.type,
                "title": content.title,
                "series_id": content.series_id,
                "audio_asset_id": content.audio_asset_id,
                "metadata": meta,
                "audio_url": asset.url,
                "duration": asset.duration_seconds,
            }
        )
    return total, items


def create_content(db: Session, obj: Content) -> Content:
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_content(db: Session, obj: Content) -> Content:
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete_content(db: Session, obj: Content) -> None:
    db.delete(obj)
    db.commit()

