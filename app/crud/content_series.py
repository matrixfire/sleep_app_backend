from __future__ import annotations

from typing import Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import ContentSeries


def get_content_series(db: Session, series_id: int) -> ContentSeries | None:
    return db.get(ContentSeries, series_id)


def list_content_series(
    db: Session,
    page: int,
    size: int,
    type: str | None = None,
) -> Tuple[int, list[ContentSeries]]:
    if page < 1:
        page = 1
    if size < 1:
        size = 10
    base = select(ContentSeries)
    count_base = select(func.count()).select_from(ContentSeries)
    if type:
        base = base.where(ContentSeries.type == type)
        count_base = count_base.where(ContentSeries.type == type)
    total = db.execute(count_base).scalar_one()
    items = (
        db.execute(
            base.order_by(ContentSeries.id.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        .scalars()
        .all()
    )
    return total, items


def create_content_series(db: Session, obj: ContentSeries) -> ContentSeries:
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_content_series(db: Session, obj: ContentSeries) -> ContentSeries:
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def delete_content_series(db: Session, obj: ContentSeries) -> None:
    db.delete(obj)
    db.commit()

