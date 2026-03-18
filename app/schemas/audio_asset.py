from __future__ import annotations

from pydantic import BaseModel, ConfigDict, HttpUrl


class AudioAssetBase(BaseModel):
    url: HttpUrl
    duration_seconds: int | None = None
    format: str | None = None
    file_size: int | None = None


class AudioAssetCreate(AudioAssetBase):
    pass


class AudioAssetUpdate(BaseModel):
    url: HttpUrl | None = None
    duration_seconds: int | None = None
    format: str | None = None
    file_size: int | None = None


class AudioAssetOut(AudioAssetBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class AudioAssetListResponse(BaseModel):
    total: int
    items: list[AudioAssetOut]

