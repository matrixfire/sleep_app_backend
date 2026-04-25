from typing import Annotated

from fastapi import APIRouter, Depends, Path
from fastapi.responses import JSONResponse

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.recommendation_manage.schemas.admin_schema import (
    RecommendationCreateSchema,
    RecommendationOutSchema,
    RecommendationQueryParam,
    RecommendationUpdateSchema,
)
from app.api.v1.module_ym_app_admin.recommendation_manage.services.admin_service import (
    RecommendationAdminService,
)
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import AuthPermission
from app.core.router_class import OperationLogRoute

RecommendationAdminRouter = APIRouter(
    route_class=OperationLogRoute,
    prefix="/admin/recommendation",
    tags=["终端推荐-运营管理"],
)


@RecommendationAdminRouter.post(
    "",
    summary="创建推荐",
    response_model=ResponseSchema[RecommendationOutSchema],
)
async def recommendation_create_controller(
    data: RecommendationCreateSchema,
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:recommendation:manage"]))],
) -> JSONResponse:
    result = await RecommendationAdminService.create_service(auth=auth, data=data)
    return SuccessResponse(data=result, msg="创建成功")


@RecommendationAdminRouter.put(
    "/{id}",
    summary="更新推荐",
    response_model=ResponseSchema[RecommendationOutSchema],
)
async def recommendation_update_controller(
    id: Annotated[int, Path(description="推荐ID")],
    data: RecommendationUpdateSchema,
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:recommendation:manage"]))],
) -> JSONResponse:
    result = await RecommendationAdminService.update_service(auth=auth, id=id, data=data)
    return SuccessResponse(data=result, msg="更新成功")


@RecommendationAdminRouter.delete(
    "/{id}",
    summary="删除推荐（软删除）",
    response_model=ResponseSchema[None],
)
async def recommendation_delete_controller(
    id: Annotated[int, Path(description="推荐ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:recommendation:manage"]))],
) -> JSONResponse:
    await RecommendationAdminService.delete_service(auth=auth, id=id)
    return SuccessResponse(msg="删除成功")


@RecommendationAdminRouter.get(
    "/list",
    summary="推荐分页列表",
    response_model=ResponseSchema[PageResultSchema],
)
async def recommendation_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[RecommendationQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:recommendation:manage"]))],
) -> JSONResponse:
    rows = await RecommendationAdminService.list_service(
        auth=auth,
        search=search,
        order_by=page.order_by,
    )
    data = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=data, msg="查询成功")
