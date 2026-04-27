from typing import Annotated

from fastapi import APIRouter, Depends, Path
from fastapi.responses import JSONResponse

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.feedback_manage.schemas.admin_schema import (
    TerminalFeedbackAdminItemSchema,
    TerminalFeedbackAdminQueryParam,
    TerminalFeedbackReplySchema,
)
from app.api.v1.module_ym_app_admin.feedback_manage.services.admin_service import (
    TerminalFeedbackAdminService,
)
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import AuthPermission

TerminalFeedbackAdminRouter = APIRouter(prefix="/admin/feedback", tags=["终端留言-运营管理"])


@TerminalFeedbackAdminRouter.get(
    "/list",
    summary="留言分页列表",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_feedback_admin_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[TerminalFeedbackAdminQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:feedback:manage"]))],
) -> JSONResponse:
    rows = await TerminalFeedbackAdminService.list_feedback_service(
        auth=auth,
        search=search,
        order_by=page.order_by,
    )
    data = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalFeedbackAdminRouter.post(
    "/{id}/read",
    summary="标记留言为已读",
    response_model=ResponseSchema[TerminalFeedbackAdminItemSchema],
)
async def terminal_feedback_admin_read_controller(
    id: Annotated[int, Path(description="留言ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:feedback:manage"]))],
) -> JSONResponse:
    data = await TerminalFeedbackAdminService.read_feedback_service(auth=auth, id=id)
    return SuccessResponse(data=data, msg="操作成功")


@TerminalFeedbackAdminRouter.post(
    "/{id}/reply",
    summary="回复留言并通知用户",
    response_model=ResponseSchema[TerminalFeedbackAdminItemSchema],
)
async def terminal_feedback_admin_reply_controller(
    id: Annotated[int, Path(description="留言ID")],
    body: TerminalFeedbackReplySchema,
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:feedback:manage"]))],
) -> JSONResponse:
    data = await TerminalFeedbackAdminService.reply_feedback_service(auth=auth, id=id, data=body)
    return SuccessResponse(data=data, msg="回复成功")


@TerminalFeedbackAdminRouter.post(
    "/{id}/resolve",
    summary="处理留言为已处理（兼容旧版）",
    response_model=ResponseSchema[TerminalFeedbackAdminItemSchema],
    deprecated=True,
)
async def terminal_feedback_admin_resolve_controller(
    id: Annotated[int, Path(description="留言ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:feedback:manage"]))],
) -> JSONResponse:
    data = await TerminalFeedbackAdminService.read_feedback_service(auth=auth, id=id)
    return SuccessResponse(data=data, msg="处理成功")
