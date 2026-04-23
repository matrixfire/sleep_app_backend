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

TerminalNapPreferenceRouter = APIRouter(prefix="/profile/preference/nap", tags=["终端-偏好-小憩"])


@TerminalNapPreferenceRouter.get(
    "",
    summary="当前终端用户小憩偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_nap_preference_get_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalPreferenceService.get_nap_preference_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalNapPreferenceRouter.patch(
    "",
    summary="更新当前终端用户小憩偏好",
    response_model=ResponseSchema[dict],
)
async def terminal_nap_preference_patch_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalPreferenceUpdateSchema,
) -> JSONResponse:
    data = await TerminalPreferenceService.update_nap_preference_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="更新成功")
