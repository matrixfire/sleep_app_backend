from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class AppUserCreate(BaseModel):
    mobile: str | None = None
    wechat_openid: str | None = None
    nickname: str | None = None
    device_sn: str | None = None
    device_mac: str | None = None
    avatar_url: str | None = None
    gender: str | None = None
    birthday: date | None = None
    constellation: str | None = None


class AppUserOut(BaseModel):
    id: int
    mobile: str | None = None
    wechat_openid: str | None = None
    nickname: str
    register_time: datetime
    device_sn: str | None = None
    device_mac: str | None = None
    avatar_url: str | None = None
    gender: str | None = None
    birthday: date | None = None
    constellation: str | None = None

    model_config = ConfigDict(from_attributes=True)


class AppUserUpdate(BaseModel):
    nickname: str | None = None
    avatar_url: str | None = None
    gender: str | None = None
    birthday: date | None = None
    constellation: str | None = None


class AppUserListResponse(BaseModel):
    total: int
    items: list[AppUserOut]

