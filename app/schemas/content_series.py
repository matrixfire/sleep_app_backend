from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ContentSeriesBase(BaseModel):
    type: str  # SOUND | MEDITATION | SLEEP
    title: str
    description: str | None = None
    cover_url: str | None = None
    total_episodes: int | None = None


class ContentSeriesCreate(ContentSeriesBase):
    pass


class ContentSeriesUpdate(BaseModel):
    type: str | None = None
    title: str | None = None
    description: str | None = None
    cover_url: str | None = None
    total_episodes: int | None = None


class ContentSeriesOut(ContentSeriesBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ContentSeriesListResponse(BaseModel):
    total: int
    items: list[ContentSeriesOut]

