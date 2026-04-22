"""Compatibility export for tests and legacy imports."""

from app.api.v1.module_ym_app_admin.user_manage.domain.behavior_event import (
    BEHAVIOR_BROWSE,
    BEHAVIOR_FAVORITE,
    BEHAVIOR_LOGIN,
    BEHAVIOR_PLAY,
    BEHAVIOR_SHARE,
    TerminalBehaviorLogEventService,
)

__all__ = [
    "BEHAVIOR_FAVORITE",
    "BEHAVIOR_PLAY",
    "BEHAVIOR_BROWSE",
    "BEHAVIOR_SHARE",
    "BEHAVIOR_LOGIN",
    "TerminalBehaviorLogEventService",
]
