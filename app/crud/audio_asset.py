from __future__ import annotations

from typing import Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AudioAsset


def get_audio_asset(db: Session, asset_id: int) -> AudioAsset | None:
    return db.get(AudioAsset, asset_id)


def list_audio_assets(db: Session, page: int, size: int) -> Tuple[int, list[AudioAsset]]:
    if page < 1:
        page = 1
    if size < 1:
        size = 10
    total = db.execute(select(func.count()).select_from(AudioAsset)).scalar_one()
    items = (
        db.execute(
            select(AudioAsset)
            .order_by(AudioAsset.id.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        .scalars()
        .all()
    )
    return total, items


def create_audio_asset(db: Session, obj: AudioAsset) -> AudioAsset:
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_audio_asset(db: Session, obj: AudioAsset) -> AudioAsset:
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete_audio_asset(db: Session, obj: AudioAsset) -> None:
    db.delete(obj)
    db.commit()

