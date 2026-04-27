from fastapi import APIRouter

from app.api.v1.module_ym_app_admin.platform_settings import daily_recommend_terminal_router
from app.api.v1.module_ym_app_admin.user_manage.api import (
    TerminalAdminRouter,
    TerminalAuthRouter,
    TerminalBehaviorQueryRouter,
    TerminalBehaviorRouter,
    TerminalBreathRecordRouter,
    TerminalBreathPreferenceRouter,
    TerminalFileRouter,
    TerminalFavoriteRouter,
    TerminalFocusRecordRouter,
    TerminalHistoryRouter,
    TerminalFocusPreferenceRouter,
    TerminalMixAdminRouter,
    TerminalMixRouter,
    TerminalMeditationRecordRouter,
    TerminalMeditationPreferenceRouter,
    TerminalNapPreferenceRouter,
    TerminalNapRecordRouter,
    TerminalProfileRouter,
    TerminalSleepPreferenceRouter,
    TerminalSleepRecordRouter,
)

terminal_router = APIRouter(prefix="/terminal")

terminal_router.include_router(TerminalAuthRouter)
terminal_router.include_router(TerminalProfileRouter)
terminal_router.include_router(TerminalSleepPreferenceRouter)
terminal_router.include_router(TerminalSleepRecordRouter)
terminal_router.include_router(TerminalNapPreferenceRouter)
terminal_router.include_router(TerminalNapRecordRouter)
terminal_router.include_router(TerminalFocusPreferenceRouter)
terminal_router.include_router(TerminalFocusRecordRouter)
terminal_router.include_router(TerminalMixRouter)
terminal_router.include_router(TerminalBreathPreferenceRouter)
terminal_router.include_router(TerminalBreathRecordRouter)
terminal_router.include_router(TerminalMeditationPreferenceRouter)
terminal_router.include_router(TerminalMeditationRecordRouter)
terminal_router.include_router(TerminalMixAdminRouter)
terminal_router.include_router(TerminalFavoriteRouter)
terminal_router.include_router(TerminalHistoryRouter)
terminal_router.include_router(TerminalBehaviorRouter)
terminal_router.include_router(TerminalBehaviorQueryRouter)
terminal_router.include_router(TerminalFileRouter)
terminal_router.include_router(daily_recommend_terminal_router)
terminal_router.include_router(TerminalAdminRouter)
