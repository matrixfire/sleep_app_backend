from __future__ import annotations

from typing import Any, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AudioAsset, AudioResource, Content


def get_audio(db: Session, audio_id: int) -> Optional[Content]:
    stmt = select(Content).where(Content.id == audio_id)
    return db.execute(stmt).scalar_one_or_none()


def get_audio_resource(db: Session, audio_id: int) -> Optional[AudioResource]:
    """Legacy lookup for user playback/sleep-record admin flows."""
    stmt = select(AudioResource).where(AudioResource.id == audio_id)
    return db.execute(stmt).scalar_one_or_none()


def list_audios(
    db: Session,
    page: int,
    size: int,
    category: Optional[str] = None,
    scene_tags: Optional[str] = None,
) -> Tuple[int, list[dict[str, Any]]]:
    if page < 1:
        page = 1
    if size < 1:
        size = 10

    def _category_to_type(cat: str | None) -> str | None:
        if not cat:
            return None
        c = cat.lower().strip()
        if c == "sound":
            return "SOUND"
        if c == "meditation":
            return "MEDITATION"
        if c == "sleep":
            return "SLEEP"
        return None

    def _type_to_category(t: str) -> str:
        upper = (t or "").upper()
        if upper == "SOUND":
            return "sound"
        if upper == "MEDITATION":
            return "meditation"
        if upper == "SLEEP":
            return "sleep"
        return "sound"

    content_type = _category_to_type(category)
    base = select(Content, AudioAsset).join(AudioAsset, AudioAsset.id == Content.audio_asset_id)
    count_base = select(func.count()).select_from(Content)
    if content_type:
        base = base.where(Content.type == content_type)
        count_base = count_base.where(Content.type == content_type)

    total = db.execute(count_base).scalar_one()
    rows = (
        db.execute(
            base.order_by(Content.id.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        .all()
    )

    # Scene-tags filtering is done in Python for now (metadata JSON differs by type).
    tags: list[str] = []
    if scene_tags:
        tags = [t.strip() for t in scene_tags.split(",") if t.strip()]

    items: list[dict[str, Any]] = []
    for content, asset in rows:
        meta = content.meta or {}
        scene_val = meta.get("scene_tags")
        if tags:
            hay = (scene_val or "")
            if not all(tag in hay for tag in tags):
                continue
        items.append(
            {
                "id": content.id,
                "title": content.title,
                "category": _type_to_category(content.type),
                "scene_tags": scene_val,
                "cover_url": meta.get("cover_url"),
                "audio_url": asset.url,
                "duration": asset.duration_seconds,
            }
        )

    return total, items


def create_audio(db: Session, *, content: Content, asset: AudioAsset) -> Content:
    db.add(asset)
    db.commit()
    db.refresh(asset)
    content.audio_asset_id = asset.id
    db.add(content)
    db.commit()
    db.refresh(content)
    return content


def update_audio(db: Session, *, content: Content, asset: AudioAsset) -> Content:
    db.add(asset)
    db.add(content)
    db.commit()
    db.refresh(asset)
    db.refresh(content)
    return content


def delete_audio(db: Session, *, content: Content, asset: AudioAsset) -> None:
    db.delete(content)
    db.delete(asset)
    db.commit()

