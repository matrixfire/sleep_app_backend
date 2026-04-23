from typing import Annotated

from fastapi import APIRouter, Depends, Path
from fastapi.responses import JSONResponse

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.services.mix_service import TerminalMixAdminService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import AuthPermission

TerminalMixAdminRouter = APIRouter(prefix="/admin", tags=["终端用户-混音-运营管理"])


@TerminalMixAdminRouter.get(
    "/user/{id}/mix/list",
    summary="终端用户混音列表（运营端）",
    description="需权限 `module_terminal:user:detail`。",
    response_model=ResponseSchema[list[dict]],
)
async def terminal_user_admin_mix_list_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:detail"]))],
) -> JSONResponse:
    data = await TerminalMixAdminService.get_user_mix_list_service(auth=auth, user_id=id)
    return SuccessResponse(data=data, msg="查询成功")
