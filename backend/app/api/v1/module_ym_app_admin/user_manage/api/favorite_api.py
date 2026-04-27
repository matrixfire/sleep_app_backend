from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.user_manage.schemas.favorite_schema import (
    FavoriteCreateSchema,
    FavoriteDeleteQueryParam,
    FavoriteListQueryParam,
    FavoriteOutSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.services.favorite_service import (
    TerminalFavoriteService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import get_current_terminal_user

TerminalFavoriteRouter = APIRouter(prefix="/favorite", tags=["终端-资源收藏"])


@TerminalFavoriteRouter.post(
    "",
    summary="收藏资源",
    response_model=ResponseSchema[FavoriteOutSchema],
)
async def terminal_favorite_create_controller(
    body: FavoriteCreateSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalFavoriteService.favorite_resource_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="收藏成功")


@TerminalFavoriteRouter.delete(
    "",
    summary="取消收藏资源",
    response_model=ResponseSchema[None],
)
async def terminal_favorite_delete_controller(
    query: Annotated[FavoriteDeleteQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    await TerminalFavoriteService.unfavorite_resource_service(
        auth=auth,
        resource_type=query.resource_type,
        resource_id=query.resource_id,
    )
    return SuccessResponse(msg="取消收藏成功")


@TerminalFavoriteRouter.get(
    "/list",
    summary="我的收藏列表",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_favorite_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[FavoriteListQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    rows = await TerminalFavoriteService.list_favorite_service(auth=auth, search=search)
    data = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=data, msg="查询成功")
