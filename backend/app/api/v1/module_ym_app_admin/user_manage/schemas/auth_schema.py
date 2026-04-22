"""Auth-facing user_manage schemas compatibility export."""

from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalUserCreateSchema,
    WeChatLoginInSchema,
)

__all__ = ["TerminalAuthSchema", "TerminalUserCreateSchema", "WeChatLoginInSchema"]
