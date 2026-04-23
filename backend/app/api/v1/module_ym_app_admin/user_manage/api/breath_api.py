from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.user_manage.schemas.breath_schema import (
    TerminalBreathRecordCreateSchema,
    TerminalBreathRecordOutSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.services.breath_service import (
    TerminalBreathRecordService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.preference_service import (
    TerminalPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalPreferenceUpdateSchema,
)
from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import get_current_terminal_user

TerminalBreathPreferenceRouter = APIRouter(
    prefix="/profile/preference/breath", tags=["终端-偏好-呼吸"]
)
TerminalBreathRecordRouter = APIRouter(prefix="/breath/record", tags=["终端-呼吸记录"])


@TerminalBreathPreferenceRouter.get(
    "",
    summary="当前终端用户呼吸偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_breath_preference_get_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalPreferenceService.get_breath_preference_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalBreathPreferenceRouter.patch(
    "",
    summary="更新当前终端用户呼吸偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_breath_preference_patch_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalPreferenceUpdateSchema,
) -> JSONResponse:
    data = await TerminalPreferenceService.update_breath_preference_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="更新成功")


@TerminalBreathRecordRouter.post(
    "",
    summary="呼吸记录打卡",
    response_model=ResponseSchema[TerminalBreathRecordOutSchema],
)
async def terminal_breath_record_create_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalBreathRecordCreateSchema,
) -> JSONResponse:
    data = await TerminalBreathRecordService.create_record_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="记录成功")


@TerminalBreathRecordRouter.get(
    "/latest",
    summary="获取最近一条呼吸记录",
    response_model=ResponseSchema[dict],
)
async def terminal_breath_record_latest_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalBreathRecordService.get_latest_record_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")
