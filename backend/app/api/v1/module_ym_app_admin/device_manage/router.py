from fastapi import APIRouter

from app.api.v1.module_ym_app_admin.device_manage.api import (
    TerminalDeviceAdminRouter,
    TerminalDeviceClientRouter,
)

terminal_device_router = APIRouter(prefix="/terminal")
terminal_device_router.include_router(TerminalDeviceClientRouter)
terminal_device_router.include_router(TerminalDeviceAdminRouter)
