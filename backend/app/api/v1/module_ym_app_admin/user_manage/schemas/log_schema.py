"""Behavior/log user_manage schemas compatibility export."""

from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalBrowseLogOutSchema,
    TerminalBrowseLogTriggerSchema,
    TerminalFavoriteLogOutSchema,
    TerminalFavoriteLogTriggerSchema,
    TerminalLoginLogOutSchema,
    TerminalPlayLogOutSchema,
    TerminalPlayLogTriggerSchema,
    TerminalShareLogOutSchema,
    TerminalShareLogTriggerSchema,
)

__all__ = [
    "TerminalFavoriteLogTriggerSchema",
    "TerminalPlayLogTriggerSchema",
    "TerminalBrowseLogTriggerSchema",
    "TerminalShareLogTriggerSchema",
    "TerminalFavoriteLogOutSchema",
    "TerminalPlayLogOutSchema",
    "TerminalBrowseLogOutSchema",
    "TerminalShareLogOutSchema",
    "TerminalLoginLogOutSchema",
]
