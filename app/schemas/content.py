from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ContentBase(BaseModel):
    type: str  # SOUND | MEDITATION | SLEEP
    title: str
    series_id: int | None = None
    audio_asset_id: int
    meta: dict[str, Any] | None = Field(
        default=None,
        validation_alias="metadata",
        serialization_alias="metadata",
    )


class ContentCreate(ContentBase):
    pass


class ContentUpdate(BaseModel):
    type: str | None = None
    title: str | None = None
    series_id: int | None = None
    audio_asset_id: int | None = None
    meta: dict[str, Any] | None = Field(
        default=None,
        validation_alias="metadata",
        serialization_alias="metadata",
    )


class ContentOut(ContentBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ContentListResponse(BaseModel):
    total: int
    items: list[ContentOut]


# ---- App-facing content (content-first, with embedded audio for playback) ----


class AppContentOut(BaseModel):
    """Content item for app listing: content fields plus optional audio_url/duration from asset."""

    id: int
    type: str  # SOUND | MEDITATION | SLEEP
    title: str
    series_id: int | None = None
    audio_asset_id: int
    meta: dict[str, Any] | None = Field(
        default=None,
        validation_alias="metadata",
        serialization_alias="metadata",
    )
    audio_url: str | None = None  # from joined AudioAsset, for convenience
    duration: int | None = None  # seconds, from joined AudioAsset

    model_config = ConfigDict(from_attributes=True)


class AppContentListResponse(BaseModel):
    total: int
    items: list[AppContentOut]

