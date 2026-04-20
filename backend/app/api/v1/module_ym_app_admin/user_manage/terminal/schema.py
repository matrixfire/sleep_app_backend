from datetime import date, datetime

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_ym_app_admin.user_manage.terminal.model import TerminalUserModel
from app.common.enums import QueueEnum
from app.core.validator import DateTimeStr


class TerminalAuthSchema(BaseModel):
    """终端用户鉴权上下文（与运营端 AuthSchema 分离，避免混用 UserModel）"""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    user: TerminalUserModel | None = Field(default=None, description="终端用户")
    check_data_scope: bool = Field(default=False, description="必须保持 False，避免走运营端数据权限")
    db: AsyncSession = Field(description="数据库会话")


class WeChatLoginInSchema(BaseModel):
    """微信小程序登录"""

    code: str = Field(..., min_length=1, description="wx.login 获取的 code")


class TerminalProfileOutSchema(BaseModel):
    """终端用户资料（对外展示）"""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="用户ID")
    openid: str = Field(..., description="微信 openid")
    nickname: str | None = Field(default=None, description="昵称")
    avatar_url: str | None = Field(default=None, description="头像")
    gender: str = Field(default="0", description="性别 0未知 1男 2女")
    birthday: date | None = Field(default=None, description="生日")
    phone: str | None = Field(default=None, description="手机号（预留）")
    last_login: datetime | None = Field(default=None, description="最近登录时间")


class TerminalProfileUpdateSchema(BaseModel):
    """更新个人资料（仅允许改安全字段）"""

    nickname: str | None = Field(default=None, max_length=64, description="昵称")
    avatar_url: str | None = Field(default=None, max_length=512, description="头像 URL")
    gender: str | None = Field(default=None, description="0/1/2")
    birthday: date | None = Field(default=None, description="生日")

    @field_validator("gender")
    @classmethod
    def gender_ok(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if v not in ("0", "1", "2"):
            raise ValueError("gender 必须为 0、1 或 2")
        return v


class TerminalUserCreateSchema(BaseModel):
    """内部创建终端用户（微信首登）"""

    openid: str = Field(..., min_length=1)
    unionid: str | None = None


class TerminalUserAdminUpdateSchema(BaseModel):
    """运营端：修改终端用户（不含 openid，避免破坏微信绑定）"""

    nickname: str | None = Field(default=None, max_length=64, description="昵称")
    avatar_url: str | None = Field(default=None, max_length=512, description="头像 URL")
    gender: str | None = Field(default=None, description="0/1/2")
    birthday: date | None = Field(default=None, description="生日")
    phone: str | None = Field(default=None, max_length=20, description="手机号")
    description: str | None = Field(default=None, description="备注")
    unionid: str | None = Field(default=None, max_length=64, description="微信 unionid")

    @field_validator("gender")
    @classmethod
    def gender_ok(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if v not in ("0", "1", "2"):
            raise ValueError("gender 必须为 0、1 或 2")
        return v


class TerminalUserAdminOutSchema(BaseModel):
    """运营端：终端用户列表/详情字段（含审计字段）"""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="主键")
    uuid: str = Field(..., description="UUID")
    openid: str = Field(..., description="微信 openid")
    unionid: str | None = Field(default=None, description="微信 unionid")
    nickname: str | None = Field(default=None, description="昵称")
    avatar_url: str | None = Field(default=None, description="头像")
    gender: str = Field(default="0", description="性别 0未知 1男 2女")
    birthday: date | None = Field(default=None, description="生日")
    phone: str | None = Field(default=None, description="手机号")
    last_login: datetime | None = Field(default=None, description="最近登录时间")
    status: str = Field(default="0", description="0启用 1停用")
    description: str | None = Field(default=None, description="备注")
    created_time: datetime = Field(..., description="创建时间")
    updated_time: datetime = Field(..., description="更新时间")


class TerminalUserQueryParam:
    """运营端：终端用户分页列表查询参数"""

    def __init__(
        self,
        openid: str | None = Query(None, description="openid 模糊"),
        nickname: str | None = Query(None, description="昵称模糊"),
        phone: str | None = Query(None, description="手机号模糊"),
        unionid: str | None = Query(None, description="unionid 模糊"),
        status: str | None = Query(None, description="状态 0启用 1停用"),
        created_time: list[DateTimeStr] | None = Query(
            None,
            description="创建时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
        updated_time: list[DateTimeStr] | None = Query(
            None,
            description="更新时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
        last_login: list[DateTimeStr] | None = Query(
            None,
            description="最近登录时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
    ) -> None:
        self.openid = (QueueEnum.like.value, openid)
        self.nickname = (QueueEnum.like.value, nickname)
        self.phone = (QueueEnum.like.value, phone)
        self.unionid = (QueueEnum.like.value, unionid)
        self.status = (QueueEnum.eq.value, status)
        if created_time and len(created_time) == 2:
            self.created_time = (QueueEnum.between.value, (created_time[0], created_time[1]))
        if updated_time and len(updated_time) == 2:
            self.updated_time = (QueueEnum.between.value, (updated_time[0], updated_time[1]))
        if last_login and len(last_login) == 2:
            self.last_login = (QueueEnum.between.value, (last_login[0], last_login[1]))
