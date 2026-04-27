"""Admin-facing user_manage schemas compatibility export."""

from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAdminDashboardOutSchema,
    TerminalBrowseLogQueryParam,
    TerminalFavoriteLogQueryParam,
    TerminalLoginLogQueryParam,
    TerminalPlayLogQueryParam,
    TerminalShareLogQueryParam,
    TerminalUserAdminOutSchema,
    TerminalUserAdminUpdateSchema,
    TerminalUserDetailOutSchema,
    TerminalUserQueryParam,
    TerminalUserStatusActionInSchema,
    TerminalUserStatusActionOutSchema,
)

__all__ = [
    "TerminalUserAdminOutSchema",
    "TerminalUserAdminUpdateSchema",
    "TerminalUserDetailOutSchema",
    "TerminalUserQueryParam",
    "TerminalAdminDashboardOutSchema",
    "TerminalUserStatusActionInSchema",
    "TerminalUserStatusActionOutSchema",
    "TerminalFavoriteLogQueryParam",
    "TerminalPlayLogQueryParam",
    "TerminalBrowseLogQueryParam",
    "TerminalShareLogQueryParam",
    "TerminalLoginLogQueryParam",
]
