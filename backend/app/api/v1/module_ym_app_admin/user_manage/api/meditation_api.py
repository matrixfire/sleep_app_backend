from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.user_manage.schemas.meditation_schema import (
    TerminalMeditationRecordCreateSchema,
    TerminalMeditationRecordOutSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.services.meditation_service import (
    TerminalMeditationRecordService,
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

TerminalMeditationPreferenceRouter = APIRouter(
    prefix="/profile/preference/meditation", tags=["终端-偏好-冥想"]
)
TerminalMeditationRecordRouter = APIRouter(prefix="/meditation/record", tags=["终端-冥想记录"])


@TerminalMeditationPreferenceRouter.get(
    "",
    summary="当前终端用户冥想偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_meditation_preference_get_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalPreferenceService.get_meditation_preference_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalMeditationPreferenceRouter.patch(
    "",
    summary="更新当前终端用户冥想偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_meditation_preference_patch_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalPreferenceUpdateSchema,
) -> JSONResponse:
    data = await TerminalPreferenceService.update_meditation_preference_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="更新成功")


@TerminalMeditationRecordRouter.post(
    "",
    summary="冥想记录打卡",
    response_model=ResponseSchema[TerminalMeditationRecordOutSchema],
)
async def terminal_meditation_record_create_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalMeditationRecordCreateSchema,
) -> JSONResponse:
    data = await TerminalMeditationRecordService.create_record_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="记录成功")


@TerminalMeditationRecordRouter.get(
    "/latest",
    summary="获取最近一条冥想记录",
    response_model=ResponseSchema[dict],
)
async def terminal_meditation_record_latest_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalMeditationRecordService.get_latest_record_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")
