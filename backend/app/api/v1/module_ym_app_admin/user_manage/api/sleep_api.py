from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.user_manage.services.preference_service import (
    TerminalPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalPreferenceUpdateSchema,
)
from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import get_current_terminal_user

TerminalSleepPreferenceRouter = APIRouter(
    prefix="/profile/preference/sleep", tags=["终端-偏好-睡眠"]
)


@TerminalSleepPreferenceRouter.get(
    "",
    summary="当前终端用户睡眠偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_sleep_preference_get_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalPreferenceService.get_sleep_preference_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalSleepPreferenceRouter.patch(
    "",
    summary="更新当前终端用户睡眠偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_sleep_preference_patch_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalPreferenceUpdateSchema,
) -> JSONResponse:
    data = await TerminalPreferenceService.update_sleep_preference_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="更新成功")
