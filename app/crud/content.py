from __future__ import annotations

from typing import Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Content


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

