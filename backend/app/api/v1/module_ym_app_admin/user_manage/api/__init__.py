from .admin_api import TerminalAdminRouter
from .breath_api import TerminalBreathPreferenceRouter
from .client_api import (
    TerminalAuthRouter,
    TerminalBehaviorRouter,
    TerminalFileRouter,
    TerminalProfileRouter,
)
from .focus_api import TerminalFocusPreferenceRouter
from .meditation_api import TerminalMeditationPreferenceRouter
from .nap_api import TerminalNapPreferenceRouter
from .sleep_api import TerminalSleepPreferenceRouter

__all__ = [
    "TerminalAdminRouter",
    "TerminalAuthRouter",
    "TerminalBehaviorRouter",
    "TerminalFileRouter",
    "TerminalProfileRouter",
    "TerminalSleepPreferenceRouter",
    "TerminalNapPreferenceRouter",
    "TerminalFocusPreferenceRouter",
    "TerminalBreathPreferenceRouter",
    "TerminalMeditationPreferenceRouter",
]
