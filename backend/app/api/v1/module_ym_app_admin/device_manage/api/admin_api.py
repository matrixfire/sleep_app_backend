from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.device_manage.schemas.admin_schema import (
    TerminalDeviceAdminQueryParam,
)
from app.api.v1.module_ym_app_admin.device_manage.services.admin_service import (
    TerminalDeviceAdminService,
)
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.dependencies import AuthPermission

TerminalDeviceAdminRouter = APIRouter(prefix="/admin/device", tags=["终端设备-运营管理"])


@TerminalDeviceAdminRouter.get(
    "/list",
    summary="设备台账列表",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_device_admin_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[TerminalDeviceAdminQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:device:manage"]))],
) -> JSONResponse:
    rows = await TerminalDeviceAdminService.list_device_service(
        auth=auth,
        search=search,
        order_by=page.order_by,
    )
    data = await PaginationService.paginate(rows, page_no=page.page_no, page_size=page.page_size)
    return SuccessResponse(data=data, msg="查询成功")
