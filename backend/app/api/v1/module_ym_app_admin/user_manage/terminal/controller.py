from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path, Request, UploadFile
from fastapi.responses import JSONResponse
from redis.asyncio.client import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_common.file.service import FileService
from app.api.v1.module_system.auth.schema import (
    AuthSchema,
    JWTOutSchema,
    LogoutPayloadSchema,
    RefreshTokenPayloadSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalBrowseLogQueryParam,
    TerminalBrowseLogTriggerSchema,
    TerminalFavoriteLogQueryParam,
    TerminalFavoriteLogTriggerSchema,
    TerminalLoginLogQueryParam,
    TerminalPlayLogQueryParam,
    TerminalPlayLogTriggerSchema,
    TerminalAuthSchema,
    TerminalProfileOutSchema,
    TerminalProfileUpdateSchema,
    TerminalShareLogQueryParam,
    TerminalShareLogTriggerSchema,
    TerminalUserAdminOutSchema,
    TerminalUserDetailOutSchema,
    TerminalUserAdminUpdateSchema,
    TerminalUserQueryParam,
    WeChatLoginInSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.service import (
    TerminalLoginService,
    TerminalPhoneBindPlaceholder,
    TerminalUserLogService,
    TerminalUserLogTriggerService,
    TerminalUserManageService,
    TerminalUserProfileService,
)
from app.common.request import PageResultSchema, PaginationService
from app.common.response import ResponseSchema, SuccessResponse
from app.core.base_params import PaginationQueryParam
from app.core.base_schema import BatchSetAvailable
from app.core.dependencies import AuthPermission, db_getter, get_current_terminal_user, redis_getter
from app.core.exceptions import CustomException
from app.core.logger import log
from app.core.router_class import OperationLogRoute
from starlette import status as http_status

TerminalAuthRouter = APIRouter(prefix="/auth", tags=["终端-认证"])

TerminalProfileRouter = APIRouter(prefix="/profile", tags=["终端-用户资料"])

TerminalBehaviorRouter = APIRouter(prefix="/behavior", tags=["终端-行为上报"])

TerminalFileRouter = APIRouter(prefix="/file", tags=["终端-文件"])

TerminalAdminRouter = APIRouter(
    route_class=OperationLogRoute,
    prefix="/admin",
    tags=["终端用户-运营管理"],
)


@TerminalFileRouter.post(
    "/upload",
    summary="终端用户上传文件",
    description="与运营端 /common/file/upload 共用同一套存储逻辑；鉴权为终端 JWT（Bearer），不要求 module_common:file:upload 权限。",
    response_model=ResponseSchema[dict],
)
async def terminal_file_upload_controller(
    file: UploadFile,
    request: Request,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    result_dict = await FileService.upload_service(base_url=str(request.base_url), file=file)
    log.info(
        "终端用户上传文件成功 terminal_user_id={} data={}",
        auth.user.id if auth.user else None,
        result_dict,
    )
    return SuccessResponse(data=result_dict, msg="上传文件成功")


@TerminalAuthRouter.post(
    "/wechat/login",
    summary="微信小程序登录",
    description="使用 wx.login 的 code 换取本系统 JWT（ MOCK 模式见 WECHAT_MINI_MOCK_ENABLE）",
    response_model=ResponseSchema[JWTOutSchema],
)
async def terminal_wechat_login_controller(
    request: Request,
    payload: WeChatLoginInSchema,
    db: Annotated[AsyncSession, Depends(db_getter)],
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    token = await TerminalLoginService.wechat_login_service(
        request=request,
        db=db,
        redis=redis,
        js_code=payload.code,
    )
    return SuccessResponse(data=token.model_dump(), msg="登录成功")


@TerminalAuthRouter.post(
    "/token/refresh",
    summary="刷新终端用户 token",
    response_model=ResponseSchema[JWTOutSchema],
)
async def terminal_refresh_token_controller(
    payload: RefreshTokenPayloadSchema,
    db: Annotated[AsyncSession, Depends(db_getter)],
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    new_token = await TerminalLoginService.refresh_token_service(
        db=db, redis=redis, refresh=payload
    )
    log.info("终端用户刷新 token 成功")
    return SuccessResponse(data=new_token.model_dump(), msg="刷新成功")


@TerminalAuthRouter.post(
    "/logout",
    summary="终端用户退出",
)
async def terminal_logout_controller(
    payload: LogoutPayloadSchema,
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    await TerminalLoginService.logout_service(redis=redis, token=payload)
    return SuccessResponse(msg="退出成功")


@TerminalAuthRouter.post(
    "/phone/bind",
    summary="绑定手机号（预留）",
    description="后续对接微信 getPhoneNumber 与 phonenumber.getPhoneNumber",
)
async def terminal_phone_bind_placeholder_controller(
    _auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    await TerminalPhoneBindPlaceholder.bind_phone_not_implemented()


@TerminalProfileRouter.get(
    "/me",
    summary="当前终端用户资料",
    response_model=ResponseSchema[TerminalProfileOutSchema],
)
async def terminal_profile_me_get_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalUserProfileService.get_profile_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")


@TerminalProfileRouter.patch(
    "/me",
    summary="更新当前终端用户资料",
    response_model=ResponseSchema[TerminalProfileOutSchema],
)
async def terminal_profile_me_patch_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalProfileUpdateSchema,
) -> JSONResponse:
    data = await TerminalUserProfileService.update_profile_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="更新成功")


@TerminalBehaviorRouter.post(
    "/favorite",
    summary="终端用户收藏行为上报",
    response_model=ResponseSchema[dict],
)
async def terminal_behavior_favorite_trigger_controller(
    body: TerminalFavoriteLogTriggerSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    row_id = await TerminalUserLogTriggerService.set_favorite_log_service(auth=auth, data=body)
    return SuccessResponse(data={"log_id": row_id}, msg="上报成功")


@TerminalBehaviorRouter.post(
    "/play",
    summary="终端用户播放行为上报",
    response_model=ResponseSchema[dict],
)
async def terminal_behavior_play_trigger_controller(
    body: TerminalPlayLogTriggerSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    row_id = await TerminalUserLogTriggerService.set_play_log_service(auth=auth, data=body)
    return SuccessResponse(data={"log_id": row_id}, msg="上报成功")


@TerminalBehaviorRouter.post(
    "/browse",
    summary="终端用户浏览行为上报",
    response_model=ResponseSchema[dict],
)
async def terminal_behavior_browse_trigger_controller(
    body: TerminalBrowseLogTriggerSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    row_id = await TerminalUserLogTriggerService.set_browse_log_service(auth=auth, data=body)
    return SuccessResponse(data={"log_id": row_id}, msg="上报成功")


@TerminalBehaviorRouter.post(
    "/share",
    summary="终端用户分享行为上报",
    response_model=ResponseSchema[dict],
)
async def terminal_behavior_share_trigger_controller(
    body: TerminalShareLogTriggerSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    row_id = await TerminalUserLogTriggerService.set_share_log_service(auth=auth, data=body)
    return SuccessResponse(data={"log_id": row_id}, msg="上报成功")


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
