from fastapi import APIRouter
from .user_manage import terminal_router as user_manage_router

ym_app_admin_router = APIRouter(prefix="/ym_app_admin")
ym_app_admin_router.include_router(user_manage_router)
