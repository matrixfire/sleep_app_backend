from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path
from fastapi.responses import JSONResponse

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.message_manage.schemas.message_schema import (
    MessageCreateSchema,
    MessageOutSchema,
    MessageQueryParam,
    MessageUpdateSchema,
)
from app.api.v1.module_ym_app_admin.message_manage.services.message_service import (
    MessageManageService,
)
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import AuthPermission
from app.core.router_class import OperationLogRoute

MessageAdminRouter = APIRouter(
    route_class=OperationLogRoute,
    prefix="/admin/message",
    tags=["终端消息-运营管理"],
)


@MessageAdminRouter.post(
    "",
    summary="创建消息",
    response_model=ResponseSchema[MessageOutSchema],
)
async def message_create_controller(
    data: MessageCreateSchema,
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:message:manage"]))],
) -> JSONResponse:
    result = await MessageManageService.create_message_service(auth=auth, data=data)
    return SuccessResponse(data=result, msg="创建成功")


@MessageAdminRouter.put(
    "/{id}",
    summary="更新消息",
    response_model=ResponseSchema[MessageOutSchema],
)
async def message_update_controller(
    data: MessageUpdateSchema,
    id: Annotated[int, Path(description="消息ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:message:manage"]))],
) -> JSONResponse:
    result = await MessageManageService.update_message_service(auth=auth, id=id, data=data)
    return SuccessResponse(data=result, msg="更新成功")


@MessageAdminRouter.get(
    "/list",
    summary="消息分页列表",
    response_model=ResponseSchema[PageResultSchema],
)
async def message_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[MessageQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:message:manage"]))],
) -> JSONResponse:
    rows = await MessageManageService.list_message_service(
        auth=auth,
        search=search,
        order_by=page.order_by,
    )
    result = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=result, msg="查询成功")


@MessageAdminRouter.post(
    "/{id}/publish",
    summary="发布消息",
    response_model=ResponseSchema[MessageOutSchema],
)
async def message_publish_controller(
    id: Annotated[int, Path(description="消息ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:message:manage"]))],
) -> JSONResponse:
    result = await MessageManageService.publish_message_service(auth=auth, id=id)
    return SuccessResponse(data=result, msg="发布成功")


@MessageAdminRouter.post(
    "/{id}/offline",
    summary="下线消息",
    response_model=ResponseSchema[MessageOutSchema],
)
async def message_offline_controller(
    id: Annotated[int, Path(description="消息ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:message:manage"]))],
) -> JSONResponse:
    result = await MessageManageService.offline_message_service(auth=auth, id=id)
    return SuccessResponse(data=result, msg="下线成功")


@MessageAdminRouter.delete(
    "/{id}",
    summary="删除消息",
    response_model=ResponseSchema[None],
)
async def message_delete_controller(
    id: Annotated[int, Path(description="消息ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:message:manage"]))],
) -> JSONResponse:
    await MessageManageService.delete_message_service(auth=auth, id=id)
    return SuccessResponse(msg="删除成功")
