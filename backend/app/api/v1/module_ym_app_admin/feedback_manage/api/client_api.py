from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.feedback_manage.schemas.client_schema import (
    TerminalFeedbackCreateSchema,
    TerminalFeedbackItemSchema,
)
from app.api.v1.module_ym_app_admin.feedback_manage.services.client_service import (
    TerminalFeedbackClientService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import get_current_terminal_user

TerminalFeedbackClientRouter = APIRouter(prefix="/feedback", tags=["终端-留言管理"])


@TerminalFeedbackClientRouter.post(
    "",
    summary="提交留言",
    response_model=ResponseSchema[TerminalFeedbackItemSchema],
)
async def terminal_feedback_create_controller(
    body: TerminalFeedbackCreateSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalFeedbackClientService.create_feedback_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="提交成功")


@TerminalFeedbackClientRouter.get(
    "/list",
    summary="我的留言历史",
    response_model=ResponseSchema[list[dict]],
)
async def terminal_feedback_list_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalFeedbackClientService.my_feedback_list_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")
