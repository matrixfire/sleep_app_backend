from .admin_api import TerminalAdminRouter
from .behavior_api import TerminalBehaviorQueryRouter
from .breath_api import TerminalBreathPreferenceRouter, TerminalBreathRecordRouter
from .client_api import (
    TerminalAuthRouter,
    TerminalBehaviorRouter,
    TerminalFileRouter,
    TerminalProfileRouter,
)
from .focus_api import TerminalFocusPreferenceRouter, TerminalFocusRecordRouter
from .favorite_api import TerminalFavoriteRouter
from .history_api import TerminalHistoryRouter
from .meditation_api import TerminalMeditationPreferenceRouter, TerminalMeditationRecordRouter
from .mix_admin_api import TerminalMixAdminRouter
from .mix_api import TerminalMixRouter
from .nap_api import TerminalNapPreferenceRouter, TerminalNapRecordRouter
from .sleep_api import TerminalSleepPreferenceRouter
from .sleep_api import TerminalSleepRecordRouter

__all__ = [
    "TerminalAdminRouter",
    "TerminalAuthRouter",
    "TerminalBehaviorRouter",
    "TerminalBehaviorQueryRouter",
    "TerminalFileRouter",
    "TerminalProfileRouter",
    "TerminalSleepPreferenceRouter",
    "TerminalSleepRecordRouter",
    "TerminalNapPreferenceRouter",
    "TerminalNapRecordRouter",
    "TerminalFocusPreferenceRouter",
    "TerminalFocusRecordRouter",
    "TerminalFavoriteRouter",
    "TerminalHistoryRouter",
    "TerminalMixRouter",
    "TerminalMixAdminRouter",
    "TerminalBreathPreferenceRouter",
    "TerminalBreathRecordRouter",
    "TerminalMeditationPreferenceRouter",
    "TerminalMeditationRecordRouter",
]
