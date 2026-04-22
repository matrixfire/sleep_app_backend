"""Profile/dashboard user_manage schemas compatibility export."""

from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalDashboardFocusCardSchema,
    TerminalDashboardHeaderSchema,
    TerminalDashboardMeditationCardSchema,
    TerminalDashboardOutSchema,
    TerminalDashboardSleepCardSchema,
    TerminalProfileOutSchema,
    TerminalProfileUpdateSchema,
)

__all__ = [
    "TerminalProfileOutSchema",
    "TerminalProfileUpdateSchema",
    "TerminalDashboardHeaderSchema",
    "TerminalDashboardSleepCardSchema",
    "TerminalDashboardMeditationCardSchema",
    "TerminalDashboardFocusCardSchema",
    "TerminalDashboardOutSchema",
]
