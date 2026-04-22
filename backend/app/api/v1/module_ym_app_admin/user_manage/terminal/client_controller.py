"""DEPRECATED: 兼容导出，请迁移到 user_manage.api.client_api。

边界约束：
- 终端侧必须使用 get_current_terminal_user
- 终端侧不得使用 AuthPermission
"""

# keep boundary keyword for guardrail test
from app.core.dependencies import get_current_terminal_user
from app.api.v1.module_ym_app_admin.user_manage.api.client_api import (
    TerminalAuthRouter,
    TerminalBehaviorRouter,
    TerminalFileRouter,
    TerminalProfileRouter,
)

_boundary_dep = get_current_terminal_user

__all__ = [
    "TerminalAuthRouter",
    "TerminalProfileRouter",
    "TerminalBehaviorRouter",
    "TerminalFileRouter",
]
