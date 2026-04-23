from fastapi import APIRouter

from app.api.v1.module_ym_app_admin.platform_settings import daily_recommend_terminal_router
from app.api.v1.module_ym_app_admin.user_manage.api import (
    TerminalAdminRouter,
    TerminalAuthRouter,
    TerminalBehaviorRouter,
    TerminalBreathPreferenceRouter,
    TerminalFileRouter,
    TerminalFocusPreferenceRouter,
    TerminalMeditationPreferenceRouter,
    TerminalNapPreferenceRouter,
    TerminalProfileRouter,
    TerminalSleepPreferenceRouter,
)

terminal_router = APIRouter(prefix="/terminal")

terminal_router.include_router(TerminalAuthRouter)
terminal_router.include_router(TerminalProfileRouter)
terminal_router.include_router(TerminalSleepPreferenceRouter)
terminal_router.include_router(TerminalNapPreferenceRouter)
terminal_router.include_router(TerminalFocusPreferenceRouter)
terminal_router.include_router(TerminalBreathPreferenceRouter)
terminal_router.include_router(TerminalMeditationPreferenceRouter)
terminal_router.include_router(TerminalBehaviorRouter)
terminal_router.include_router(TerminalFileRouter)
terminal_router.include_router(daily_recommend_terminal_router)
terminal_router.include_router(TerminalAdminRouter)
