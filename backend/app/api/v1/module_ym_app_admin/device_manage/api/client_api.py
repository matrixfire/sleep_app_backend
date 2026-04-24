from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.device_manage.schemas.client_schema import (
    TerminalDeviceBindSchema,
    TerminalDeviceItemSchema,
    TerminalDeviceUnbindSchema,
)
from app.api.v1.module_ym_app_admin.device_manage.services.client_service import (
    TerminalDeviceClientService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import get_current_terminal_user

TerminalDeviceClientRouter = APIRouter(prefix="/device", tags=["终端-设备管理"])


@TerminalDeviceClientRouter.post(
    "/bind",
    summary="绑定设备（占位CRUD）",
    response_model=ResponseSchema[TerminalDeviceItemSchema],
)
async def terminal_device_bind_controller(
    body: TerminalDeviceBindSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalDeviceClientService.bind_device_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="绑定成功")


@TerminalDeviceClientRouter.post(
    "/unbind",
    summary="解绑设备（占位CRUD）",
    response_model=ResponseSchema[None],
)
async def terminal_device_unbind_controller(
    body: TerminalDeviceUnbindSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    await TerminalDeviceClientService.unbind_device_service(auth=auth, data=body)
    return SuccessResponse(msg="解绑成功")


@TerminalDeviceClientRouter.get(
    "/list",
    summary="我的设备列表",
    response_model=ResponseSchema[list[dict]],
)
async def terminal_device_list_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalDeviceClientService.list_my_device_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")
