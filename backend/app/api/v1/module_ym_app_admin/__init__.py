from app.api.v1.module_ym_app_admin.device_manage import terminal_device_router
from app.api.v1.module_ym_app_admin.feedback_manage import terminal_feedback_router
from app.api.v1.module_ym_app_admin.message_manage import terminal_message_router
from app.api.v1.module_ym_app_admin.recommendation_manage import terminal_recommendation_router
from app.api.v1.module_ym_app_admin.user_manage import terminal_router

__all__ = [
    "terminal_router",
    "terminal_message_router",
    "terminal_feedback_router",
    "terminal_device_router",
    "terminal_recommendation_router",
]
