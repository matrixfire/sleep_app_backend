from datetime import date, datetime

from sqlalchemy import Date, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.common.enums import PermissionFilterStrategy
from app.core.base_model import MappedBase, ModelMixin


class TerminalUserModel(ModelMixin):
    """
    C 端终端用户（与 sys_user 分离；微信小程序等）

    gender: 0 未知 / 1 男 / 2 女（与 status 字段一样用字符串存储便于与前端对齐）
    """

    __tablename__: str = "terminal_user"
    __table_args__: dict[str, str] = {"comment": "终端用户表"}
    __permission_strategy__ = PermissionFilterStrategy.DATA_SCOPE

    openid: Mapped[str] = mapped_column(
        String(64), nullable=False, unique=True, index=True, comment="微信 openid"
    )
    unionid: Mapped[str | None] = mapped_column(
        String(64), default=None, nullable=True, index=True, comment="微信 unionid"
    )
    nickname: Mapped[str | None] = mapped_column(String(64), default=None, comment="昵称")
    avatar_url: Mapped[str | None] = mapped_column(
        String(512), default=None, comment="头像 URL"
    )
    gender: Mapped[str] = mapped_column(
        String(10), default="0", nullable=False, comment="性别 0未知 1男 2女"
    )
    birthday: Mapped[date | None] = mapped_column(Date, default=None, comment="生日")
    phone: Mapped[str | None] = mapped_column(
        String(20), default=None, nullable=True, comment="手机号（预留，暂未启用绑定）"
    )
    last_login: Mapped[datetime | None] = mapped_column(
        DateTime, default=None, comment="最近登录时间"
    )
    register_source: Mapped[str | None] = mapped_column(
        String(32),
        default=None,
        nullable=True,
        comment="注册来源：miniprogram / app 等",
    )
    # 预留：解密手机号的 session_key 仅服务端短期使用时可存 redis，不存库
