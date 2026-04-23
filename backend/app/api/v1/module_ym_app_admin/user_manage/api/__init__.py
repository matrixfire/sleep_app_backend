from .admin_api import TerminalAdminRouter
from .breath_api import TerminalBreathPreferenceRouter, TerminalBreathRecordRouter
from .client_api import (
    TerminalAuthRouter,
    TerminalBehaviorRouter,
    TerminalFileRouter,
    TerminalProfileRouter,
)
from .focus_api import TerminalFocusPreferenceRouter, TerminalFocusRecordRouter
from .meditation_api import TerminalMeditationPreferenceRouter, TerminalMeditationRecordRouter
from .nap_api import TerminalNapPreferenceRouter, TerminalNapRecordRouter
from .sleep_api import TerminalSleepPreferenceRouter
from .sleep_api import TerminalSleepRecordRouter

__all__ = [
    "TerminalAdminRouter",
    "TerminalAuthRouter",
    "TerminalBehaviorRouter",
    "TerminalFileRouter",
    "TerminalProfileRouter",
    "TerminalSleepPreferenceRouter",
    "TerminalSleepRecordRouter",
    "TerminalNapPreferenceRouter",
    "TerminalNapRecordRouter",
    "TerminalFocusPreferenceRouter",
    "TerminalFocusRecordRouter",
    "TerminalBreathPreferenceRouter",
    "TerminalBreathRecordRouter",
    "TerminalMeditationPreferenceRouter",
    "TerminalMeditationRecordRouter",
]
