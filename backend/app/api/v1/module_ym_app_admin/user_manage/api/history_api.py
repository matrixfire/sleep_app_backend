from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.user_manage.schemas.history_schema import (
    HistoryDeleteQueryParam,
    HistoryListQueryParam,
)
from app.api.v1.module_ym_app_admin.user_manage.services.history_service import (
    TerminalHistoryService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import get_current_terminal_user

TerminalHistoryRouter = APIRouter(prefix="/history", tags=["终端-历史记录"])


@TerminalHistoryRouter.get(
    "/list",
    summary="历史记录列表",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_history_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[HistoryListQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    rows = await TerminalHistoryService.list_history_service(auth=auth, search=search)
    data = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalHistoryRouter.delete(
    "",
    summary="删除/清空历史记录",
    response_model=ResponseSchema[None],
)
async def terminal_history_delete_controller(
    search: Annotated[HistoryDeleteQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    await TerminalHistoryService.delete_history_service(auth=auth, search=search)
    return SuccessResponse(msg="操作成功")
