from fastapi import APIRouter

from app.api.v1.module_ym_app_admin.message_manage.api import (
    MessageAdminRouter,
    MessageClientRouter,
)

terminal_message_router = APIRouter(prefix="/terminal")
terminal_message_router.include_router(MessageAdminRouter)
terminal_message_router.include_router(MessageClientRouter)
