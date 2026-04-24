from typing import Annotated

from fastapi import APIRouter, Depends, Path
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.message_manage.schemas.client_message_schema import (
    TerminalMessageListItemSchema,
    TerminalMessageUnreadCountSchema,
)
from app.api.v1.module_ym_app_admin.message_manage.services.client_message_service import (
    TerminalClientMessageService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import get_current_terminal_user
from app.core.router_class import OperationLogRoute

MessageClientRouter = APIRouter(
    route_class=OperationLogRoute,
    prefix="/message",
    tags=["终端消息-我的消息"],
)


@MessageClientRouter.get(
    "/list",
    summary="我的消息列表",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_message_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    rows = await TerminalClientMessageService.list_message_service(auth=auth)
    result = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=result, msg="查询成功")


@MessageClientRouter.post(
    "/{id}/read",
    summary="标记消息已读",
    response_model=ResponseSchema[None],
)
async def terminal_message_read_controller(
    id: Annotated[int, Path(description="消息ID")],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    await TerminalClientMessageService.mark_read_service(auth=auth, message_id=id)
    return SuccessResponse(msg="标记已读成功")


@MessageClientRouter.get(
    "/unread/count",
    summary="未读消息数量",
    response_model=ResponseSchema[TerminalMessageUnreadCountSchema],
)
async def terminal_message_unread_count_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    result = await TerminalClientMessageService.unread_count_service(auth=auth)
    return SuccessResponse(data=result, msg="查询成功")
