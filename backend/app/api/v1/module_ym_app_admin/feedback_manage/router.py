from fastapi import APIRouter

from app.api.v1.module_ym_app_admin.feedback_manage.api import (
    TerminalFeedbackAdminRouter,
    TerminalFeedbackClientRouter,
)

terminal_feedback_router = APIRouter(prefix="/terminal")
terminal_feedback_router.include_router(TerminalFeedbackClientRouter)
terminal_feedback_router.include_router(TerminalFeedbackAdminRouter)
