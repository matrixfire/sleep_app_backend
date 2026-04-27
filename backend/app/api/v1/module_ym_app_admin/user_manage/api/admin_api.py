from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path
from fastapi.responses import JSONResponse
from redis.asyncio.client import Redis
from starlette import status as http_status

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.services.admin_manage_service import (
    TerminalUserManageService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.user_log_query_service import (
    TerminalUserLogService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAdminDashboardOutSchema,
    TerminalBrowseLogQueryParam,
    TerminalFavoriteLogQueryParam,
    TerminalLoginLogQueryParam,
    TerminalPlayLogQueryParam,
    TerminalShareLogQueryParam,
    TerminalUserAdminOutSchema,
    TerminalUserAdminUpdateSchema,
    TerminalUserStatusActionInSchema,
    TerminalUserStatusActionOutSchema,
    TerminalUserDetailOutSchema,
    TerminalUserQueryParam,
)
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.base_schema import BatchSetAvailable
from app.core.dependencies import AuthPermission, redis_getter
from app.core.exceptions import CustomException
from app.core.logger import log
from app.core.router_class import OperationLogRoute

TerminalAdminRouter = APIRouter(
    route_class=OperationLogRoute,
    prefix="/admin",
    tags=["终端用户-运营管理"],
)


@TerminalAdminRouter.get(
    "/user/list",
    summary="终端用户分页列表（运营端）",
    description="使用后台管理员 JWT，需菜单权限 `module_terminal:user:query`（超级管理员不受限）。",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_user_admin_list_controller(
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[TerminalUserQueryParam, Depends()],
    redis: Annotated[Redis, Depends(redis_getter)],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:query"]))],
) -> JSONResponse:
    rows = await TerminalUserManageService.get_terminal_user_list_service(
        auth=auth,
        redis=redis,
        search=search,
        order_by=page.order_by,
    )
    result_dict = await PaginationService.paginate(
        data_list=rows,
        page_no=page.page_no,
        page_size=page.page_size,
    )
    log.info("运营端查询终端用户列表成功 total=%s", result_dict.get("total"))
    return SuccessResponse(data=result_dict, msg="查询成功")


@TerminalAdminRouter.get(
    "/user/detail/{id}",
    summary="终端用户详情（运营端）",
    description="需权限 `module_terminal:user:detail`。",
    response_model=ResponseSchema[TerminalUserDetailOutSchema],
)
async def terminal_user_admin_detail_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    redis: Annotated[Redis, Depends(redis_getter)],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:detail"]))],
) -> JSONResponse:
    data = await TerminalUserManageService.get_terminal_user_detail_service(
        auth=auth, redis=redis, id=id
    )
    log.info("运营端查询终端用户详情成功 id=%s", id)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalAdminRouter.get(
    "/user/{id}/dashboard",
    summary="终端用户业务数据看板（运营端）",
    description="需权限 `module_terminal:user:detail`。",
    response_model=ResponseSchema[TerminalAdminDashboardOutSchema],
)
async def terminal_user_admin_dashboard_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:detail"]))],
) -> JSONResponse:
    data = await TerminalUserManageService.get_terminal_user_dashboard_service(auth=auth, id=id)
    log.info("运营端查询终端用户业务看板成功 id=%s", id)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalAdminRouter.post(
    "/user/{id}/ban",
    summary="封禁终端用户（运营端）",
    description="需权限 `module_terminal:user:update`。将用户状态置为 1（封禁），并阻断 C 端后续访问。",
    response_model=ResponseSchema[TerminalUserStatusActionOutSchema],
)
async def terminal_user_admin_ban_controller(
    data: TerminalUserStatusActionInSchema,
    id: Annotated[int, Path(description="终端用户主键 ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:update"]))],
) -> JSONResponse:
    result = await TerminalUserManageService.ban_terminal_user_service(auth=auth, id=id)
    log.info("运营端封禁终端用户成功 id=%s remark=%s", id, data.operator_remark)
    return SuccessResponse(data=result, msg="封禁成功")


@TerminalAdminRouter.post(
    "/user/{id}/unban",
    summary="解封终端用户（运营端）",
    description="需权限 `module_terminal:user:update`。将用户状态恢复为 0（正常）。",
    response_model=ResponseSchema[TerminalUserStatusActionOutSchema],
)
async def terminal_user_admin_unban_controller(
    data: TerminalUserStatusActionInSchema,
    id: Annotated[int, Path(description="终端用户主键 ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:update"]))],
) -> JSONResponse:
    result = await TerminalUserManageService.unban_terminal_user_service(auth=auth, id=id)
    log.info("运营端解封终端用户成功 id=%s remark=%s", id, data.operator_remark)
    return SuccessResponse(data=result, msg="解封成功")


@TerminalAdminRouter.get(
    "/user/{id}/favorite/logs",
    summary="终端用户收藏记录（运营端）",
    description="需权限 `module_terminal:user:detail`。",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_user_admin_favorite_log_list_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[TerminalFavoriteLogQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:detail"]))],
) -> JSONResponse:
    rows = await TerminalUserLogService.get_favorite_log_list_service(
        auth=auth,
        user_id=id,
        search=search,
        order_by=page.order_by,
    )
    result_dict = await PaginationService.paginate(
        data_list=rows,
        page_no=page.page_no,
        page_size=page.page_size,
    )
    return SuccessResponse(data=result_dict, msg="查询成功")


@TerminalAdminRouter.get(
    "/user/{id}/play/logs",
    summary="终端用户播放记录（运营端）",
    description="需权限 `module_terminal:user:detail`。",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_user_admin_play_log_list_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[TerminalPlayLogQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:detail"]))],
) -> JSONResponse:
    rows = await TerminalUserLogService.get_play_log_list_service(
        auth=auth,
        user_id=id,
        search=search,
        order_by=page.order_by,
    )
    result_dict = await PaginationService.paginate(
        data_list=rows,
        page_no=page.page_no,
        page_size=page.page_size,
    )
    return SuccessResponse(data=result_dict, msg="查询成功")


@TerminalAdminRouter.get(
    "/user/{id}/browse/logs",
    summary="终端用户浏览记录（运营端）",
    description="需权限 `module_terminal:user:detail`。",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_user_admin_browse_log_list_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[TerminalBrowseLogQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:detail"]))],
) -> JSONResponse:
    rows = await TerminalUserLogService.get_browse_log_list_service(
        auth=auth,
        user_id=id,
        search=search,
        order_by=page.order_by,
    )
    result_dict = await PaginationService.paginate(
        data_list=rows,
        page_no=page.page_no,
        page_size=page.page_size,
    )
    return SuccessResponse(data=result_dict, msg="查询成功")


@TerminalAdminRouter.get(
    "/user/{id}/share/logs",
    summary="终端用户分享记录（运营端）",
    description="需权限 `module_terminal:user:detail`。",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_user_admin_share_log_list_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[TerminalShareLogQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:detail"]))],
) -> JSONResponse:
    rows = await TerminalUserLogService.get_share_log_list_service(
        auth=auth,
        user_id=id,
        search=search,
        order_by=page.order_by,
    )
    result_dict = await PaginationService.paginate(
        data_list=rows,
        page_no=page.page_no,
        page_size=page.page_size,
    )
    return SuccessResponse(data=result_dict, msg="查询成功")


@TerminalAdminRouter.get(
    "/user/{id}/login/logs",
    summary="终端用户登录记录（运营端）",
    description="需权限 `module_terminal:user:detail`。",
    response_model=ResponseSchema[PageResultSchema],
)
async def terminal_user_admin_login_log_list_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    page: Annotated[PaginationQueryParam, Depends()],
    search: Annotated[TerminalLoginLogQueryParam, Depends()],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:detail"]))],
) -> JSONResponse:
    rows = await TerminalUserLogService.get_login_log_list_service(
        auth=auth,
        user_id=id,
        search=search,
        order_by=page.order_by,
    )
    result_dict = await PaginationService.paginate(
        data_list=rows,
        page_no=page.page_no,
        page_size=page.page_size,
    )
    return SuccessResponse(data=result_dict, msg="查询成功")


@TerminalAdminRouter.put(
    "/user/update/{id}",
    summary="修改终端用户（运营端）",
    description="需权限 `module_terminal:user:update`。不可修改 openid。",
    response_model=ResponseSchema[TerminalUserAdminOutSchema],
)
async def terminal_user_admin_update_controller(
    data: TerminalUserAdminUpdateSchema,
    id: Annotated[int, Path(description="终端用户主键 ID")],
    redis: Annotated[Redis, Depends(redis_getter)],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:update"]))],
) -> JSONResponse:
    result = await TerminalUserManageService.update_terminal_user_service(
        auth=auth, redis=redis, id=id, data=data
    )
    log.info("运营端修改终端用户成功 id=%s", id)
    return SuccessResponse(data=result, msg="修改成功")


@TerminalAdminRouter.post(
    "/user/{id}/password/reset",
    summary="重置密码（占位）",
    description="终端用户为微信 OAuth 登录，无主站密码；接口占位供前端联调，返回 HTTP 501。",
)
async def terminal_user_admin_password_reset_placeholder_controller(
    id: Annotated[int, Path(description="终端用户主键 ID")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:update"]))],
) -> JSONResponse:
    log.info("终端用户重置密码占位请求 id=%s", id)
    raise CustomException(
        msg="终端用户使用微信登录，不支持本地密码重置；如需限制访问请停用账号或使用后续扩展能力。",
        code=501,
        status_code=http_status.HTTP_501_NOT_IMPLEMENTED,
    )


@TerminalAdminRouter.delete(
    "/user/delete",
    summary="删除终端用户（运营端）",
    description="需权限 `module_terminal:user:delete`。仅允许删除已停用（status=1）的用户。",
    response_model=ResponseSchema[None],
)
async def terminal_user_admin_delete_controller(
    ids: Annotated[list[int], Body(description="终端用户 ID 列表")],
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:delete"]))],
) -> JSONResponse:
    await TerminalUserManageService.delete_terminal_user_service(auth=auth, ids=ids)
    log.info("运营端删除终端用户成功 ids=%s", ids)
    return SuccessResponse(msg="删除成功")


@TerminalAdminRouter.patch(
    "/user/available/setting",
    summary="批量启用/停用终端用户（运营端）",
    description="需权限 `module_terminal:user:patch`。status：0 启用，1 停用；停用后已登录 token 将在下次请求时被拒绝。",
    response_model=ResponseSchema[None],
)
async def terminal_user_admin_available_controller(
    data: BatchSetAvailable,
    auth: Annotated[AuthSchema, Depends(AuthPermission(["module_terminal:user:patch"]))],
) -> JSONResponse:
    await TerminalUserManageService.set_terminal_user_available_service(auth=auth, data=data)
    log.info("运营端批量修改终端用户状态成功 ids=%s status=%s", data.ids, data.status)
    return SuccessResponse(msg="状态更新成功")
