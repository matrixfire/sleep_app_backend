"""Admin-facing user_manage schemas compatibility export."""

from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalBrowseLogQueryParam,
    TerminalFavoriteLogQueryParam,
    TerminalLoginLogQueryParam,
    TerminalPlayLogQueryParam,
    TerminalShareLogQueryParam,
    TerminalUserAdminOutSchema,
    TerminalUserAdminUpdateSchema,
    TerminalUserDetailOutSchema,
    TerminalUserQueryParam,
)

__all__ = [
    "TerminalUserAdminOutSchema",
    "TerminalUserAdminUpdateSchema",
    "TerminalUserDetailOutSchema",
    "TerminalUserQueryParam",
    "TerminalFavoriteLogQueryParam",
    "TerminalPlayLogQueryParam",
    "TerminalBrowseLogQueryParam",
    "TerminalShareLogQueryParam",
    "TerminalLoginLogQueryParam",
]
