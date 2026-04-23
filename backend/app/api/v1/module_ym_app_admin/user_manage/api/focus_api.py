from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.user_manage.schemas.focus_schema import (
    TerminalFocusRecordCreateSchema,
    TerminalFocusRecordOutSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.services.focus_service import (
    TerminalFocusRecordService,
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

TerminalFocusPreferenceRouter = APIRouter(
    prefix="/profile/preference/focus", tags=["终端-偏好-专注"]
)
TerminalFocusRecordRouter = APIRouter(prefix="/focus/record", tags=["终端-专注记录"])


@TerminalFocusPreferenceRouter.get(
    "",
    summary="当前终端用户专注偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_focus_preference_get_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalPreferenceService.get_focus_preference_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalFocusPreferenceRouter.patch(
    "",
    summary="更新当前终端用户专注偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_focus_preference_patch_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalPreferenceUpdateSchema,
) -> JSONResponse:
    data = await TerminalPreferenceService.update_focus_preference_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="更新成功")


@TerminalFocusRecordRouter.post(
    "",
    summary="专注记录打卡",
    response_model=ResponseSchema[TerminalFocusRecordOutSchema],
)
async def terminal_focus_record_create_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalFocusRecordCreateSchema,
) -> JSONResponse:
    data = await TerminalFocusRecordService.create_record_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="记录成功")


@TerminalFocusRecordRouter.get(
    "/latest",
    summary="获取最近一条专注记录",
    response_model=ResponseSchema[dict],
)
async def terminal_focus_record_latest_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalFocusRecordService.get_latest_record_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")
