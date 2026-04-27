from typing import Annotated

from fastapi import APIRouter, Depends, Path
from fastapi.responses import JSONResponse

from app.api.v1.module_ym_app_admin.user_manage.schemas.mix_schema import (
    TerminalMixCreateSchema,
    TerminalMixListOutSchema,
    TerminalMixOutSchema,
    TerminalMixUpdateSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.services.mix_service import TerminalMixService
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import get_current_terminal_user

TerminalMixRouter = APIRouter(prefix="/mix", tags=["终端-混音空间"])


@TerminalMixRouter.post(
    "",
    summary="创建混音空间",
    response_model=ResponseSchema[TerminalMixOutSchema],
)
async def terminal_mix_create_controller(
    body: TerminalMixCreateSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalMixService.create_mix_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="创建成功")


@TerminalMixRouter.get(
    "/list",
    summary="我的混音列表",
    response_model=ResponseSchema[TerminalMixListOutSchema],
)
async def terminal_mix_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalMixService.get_mix_list_service(
        auth=auth, page_no=page.page_no, page_size=page.page_size
    )
    return SuccessResponse(data=data, msg="查询成功")


@TerminalMixRouter.get(
    "/{mix_id}",
    summary="混音详情",
    response_model=ResponseSchema[TerminalMixOutSchema],
)
async def terminal_mix_detail_controller(
    mix_id: Annotated[int, Path(description="混音 ID")],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalMixService.get_mix_detail_service(auth=auth, mix_id=mix_id)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalMixRouter.patch(
    "/{mix_id}",
    summary="更新混音",
    response_model=ResponseSchema[TerminalMixOutSchema],
)
async def terminal_mix_update_controller(
    mix_id: Annotated[int, Path(description="混音 ID")],
    body: TerminalMixUpdateSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalMixService.update_mix_service(auth=auth, mix_id=mix_id, data=body)
    return SuccessResponse(data=data, msg="更新成功")


@TerminalMixRouter.delete(
    "/{mix_id}",
    summary="删除混音",
    response_model=ResponseSchema[None],
)
async def terminal_mix_delete_controller(
    mix_id: Annotated[int, Path(description="混音 ID")],
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    await TerminalMixService.delete_mix_service(auth=auth, mix_id=mix_id)
    return SuccessResponse(msg="删除成功")
