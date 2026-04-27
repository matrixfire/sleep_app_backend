from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.user_manage.services.behavior_query_service import (
    TerminalBehaviorQueryService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import get_current_terminal_user

TerminalBehaviorQueryRouter = APIRouter(prefix="/behavior", tags=["终端-行为查询"])


@TerminalBehaviorQueryRouter.get(
    "/favorite/list",
    summary="我的收藏列表",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_behavior_favorite_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    rows = await TerminalBehaviorQueryService.get_favorite_list_service(auth=auth)
    data = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalBehaviorQueryRouter.get(
    "/history/play",
    summary="我的播放历史",
    description="【已废弃】请迁移到 GET /terminal/history/list?action_type=PLAY，返回聚合去重后的最新历史。",
    response_model=ResponseSchema[PageResultSchema],
    deprecated=True,
)
async def terminal_behavior_play_history_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    rows = await TerminalBehaviorQueryService.get_play_history_service(auth=auth)
    data = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalBehaviorQueryRouter.get(
    "/history/browse",
    summary="我的浏览历史",
    description="【已废弃】请迁移到 GET /terminal/history/list?action_type=BROWSE，返回聚合去重后的最新历史。",
    response_model=ResponseSchema[PageResultSchema],
    deprecated=True,
)
async def terminal_behavior_browse_history_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    rows = await TerminalBehaviorQueryService.get_browse_history_service(auth=auth)
    data = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=data, msg="查询成功")
