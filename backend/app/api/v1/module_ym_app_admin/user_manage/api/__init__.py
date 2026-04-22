from .admin_api import TerminalAdminRouter
from .client_api import (
    TerminalAuthRouter,
    TerminalBehaviorRouter,
    TerminalFileRouter,
    TerminalProfileRouter,
)

__all__ = [
    "TerminalAdminRouter",
    "TerminalAuthRouter",
    "TerminalBehaviorRouter",
    "TerminalFileRouter",
    "TerminalProfileRouter",
]
