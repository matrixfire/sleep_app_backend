from fastapi import APIRouter

from app.api.v1.module_ym_app_admin.platform_settings import daily_recommend_terminal_router
from .admin_controller import TerminalAdminRouter
from .client_controller import (
    TerminalAuthRouter,
    TerminalBehaviorRouter,
    TerminalFileRouter,
    TerminalProfileRouter,
)

terminal_router = APIRouter(prefix="/terminal")

terminal_router.include_router(TerminalAuthRouter)
terminal_router.include_router(TerminalProfileRouter)
terminal_router.include_router(TerminalBehaviorRouter)
terminal_router.include_router(TerminalFileRouter)
terminal_router.include_router(daily_recommend_terminal_router)
terminal_router.include_router(TerminalAdminRouter)
