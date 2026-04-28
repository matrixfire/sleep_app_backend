from typing import Annotated

from fastapi import APIRouter, Depends, Request, UploadFile
from fastapi.responses import JSONResponse
from redis.asyncio.client import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_common.file.service import FileService
from app.api.v1.module_system.auth.schema import (
    JWTOutSchema,
    LogoutPayloadSchema,
    RefreshTokenPayloadSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    PhoneCodeSendInSchema,
    PhoneCodeSendOutSchema,
    PhoneLoginOutSchema,
    PhoneLoginInSchema,
    TerminalAuthSchema,
    TerminalBrowseLogTriggerSchema,
    TerminalDashboardOutSchema,
    TerminalFavoriteLogTriggerSchema,
    TerminalHomepagePreferenceSixOutSchema,
    TerminalHomepagePreferenceSixUpdateSchema,
    TerminalPlayLogTriggerSchema,
    TerminalProfileOutSchema,
    TerminalProfileUpdateSchema,
    TerminalShareLogTriggerSchema,
    WeChatLoginInSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.services.auth_service import (
    TerminalLoginService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.sms_auth_service import (
    TerminalSmsAuthService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.profile_service import (
    TerminalPhoneBindPlaceholder,
    TerminalUserProfileService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.preference_service import (
    TerminalPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.user_log_trigger_service import (
    TerminalUserLogTriggerService,
)
from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import db_getter, get_current_terminal_user, redis_getter
from app.core.exceptions import CustomException
from app.core.logger import log

# API routers for terminal app (frontend app) functions
TerminalAuthRouter = APIRouter(prefix="/auth", tags=["终端-认证"])  # Authentication endpoints
TerminalProfileRouter = APIRouter(prefix="/profile", tags=["终端-用户资料"])  # User profile endpoints
TerminalBehaviorRouter = APIRouter(prefix="/behavior", tags=["终端-行为上报"])  # User behavior reporting
TerminalFileRouter = APIRouter(prefix="/file", tags=["终端-文件"])  # File upload endpoints


@TerminalFileRouter.post(
    "/upload",
    summary="终端用户上传文件",  # "Terminal user file upload"
    description="与运营端 /common/file/upload 共用同一套存储逻辑；鉴权为终端 JWT（Bearer），不要求 module_common:file:upload 权限。",
    response_model=ResponseSchema[dict],
)
async def terminal_file_upload_controller(
    file: UploadFile,
    request: Request,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Terminal user's file upload endpoint.
    Uses the same storage logic as operator backend; uses JWT Bearer auth.
    """
    result_dict = await FileService.upload_image_service(base_url=str(request.base_url), file=file)
    log.info(
        "终端用户上传文件成功 terminal_user_id={} data={}",  # Terminal user successfully uploaded file
        auth.user.id if auth.user else None,
        result_dict,
    )
    return SuccessResponse(data=result_dict, msg="上传文件成功")  # "Upload successful"


@TerminalAuthRouter.post(
    "/wechat/login",
    summary="微信小程序登录",  # "WeChat Mini Program login"
    description="使用 wx.login 的 code 换取本系统 JWT（ MOCK 模式见 WECHAT_MINI_MOCK_ENABLE）",  # Use wx.login code for JWT; see MOCK mode
    response_model=ResponseSchema[JWTOutSchema],
)
async def terminal_wechat_login_controller(
    request: Request,
    payload: WeChatLoginInSchema,
    db: Annotated[AsyncSession, Depends(db_getter)],
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    """
    WeChat Mini Program login: exchanges wx.login code for system JWT.
    """
    token = await TerminalLoginService.wechat_login_service(
        request=request,
        db=db,
        redis=redis,
        js_code=payload.code,
    )
    return SuccessResponse(data=token.model_dump(), msg="登录成功")  # "Login successful"


@TerminalAuthRouter.post(
    "/phone/code/send",
    summary="APP 手机验证码发送",  # "Send app phone verification code"
    description="发送 APP 登录短信验证码（已支持腾讯云实发；未启用或配置不完整时自动降级为日志发送）",
    response_model=ResponseSchema[PhoneCodeSendOutSchema],
)
async def terminal_phone_code_send_controller(
    payload: PhoneCodeSendInSchema,
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    """
    Send SMS code for app login.
    Uses Tencent SMS when enabled and fully configured; otherwise falls back to log-only delivery.
    """
    data = await TerminalSmsAuthService.send_code_service(
        redis=redis,
        phone=payload.phone,
        scene=payload.scene or "app_login",
    )
    response_data = data.model_dump()
    response_data["status_code"] = 200
    return SuccessResponse(data=response_data, msg="验证码发送成功")  # "SMS code sent successfully"


@TerminalAuthRouter.post(
    "/phone/login",
    summary="APP 手机验证码登录",  # "App phone verification code login"
    description="校验短信验证码后，执行终端用户注册/登录并返回 JWT",  # Validate code then login/register + return JWT
    response_model=ResponseSchema[PhoneLoginOutSchema],
)
async def terminal_phone_login_controller(
    request: Request,
    payload: PhoneLoginInSchema,
    db: Annotated[AsyncSession, Depends(db_getter)],
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    """
    Login or register using phone/SMS code, then return JWT token.
    """
    token = await TerminalSmsAuthService.phone_login_service(
        request=request,
        db=db,
        redis=redis,
        phone=payload.phone,
        code=payload.code,
        scene=payload.scene or "app_login",
    )
    data = token.model_dump()
    data["status_code"] = 200
    return SuccessResponse(data=data, msg="登录成功")  # "Login successful"


@TerminalAuthRouter.post(
    "/token/refresh",
    summary="刷新终端用户 token",  # "Refresh terminal user token"
    response_model=ResponseSchema[JWTOutSchema],
)
async def terminal_refresh_token_controller(
    payload: RefreshTokenPayloadSchema,
    db: Annotated[AsyncSession, Depends(db_getter)],
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    """
    Refresh JWT token for terminal user.
    """
    new_token = await TerminalLoginService.refresh_token_service(
        db=db, redis=redis, refresh=payload
    )
    log.info("终端用户刷新 token 成功")  # "Terminal user successfully refreshed token"
    return SuccessResponse(data=new_token.model_dump(), msg="刷新成功")  # "Refresh successful"


@TerminalAuthRouter.post(
    "/logout",
    summary="终端用户退出",  # "Terminal user logout"
    description="终端用户退出登录。token 通过请求体传入（非 Authorization 头）。",
    response_model=ResponseSchema[None],
)
async def terminal_logout_controller(
    payload: LogoutPayloadSchema,
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    """
    Logout endpoint for terminal user.
    """
    await TerminalLoginService.logout_service(redis=redis, token=payload)
    return SuccessResponse(msg="退出成功")  # "Logout successful"


@TerminalAuthRouter.post(
    "/cancel",
    summary="终端用户注销（v0.1）",  # "Terminal user cancel account (v0.1)"
    description="逻辑注销账号并立即失效该账号全部终端会话。",  # Cancel account and invalidate all terminal sessions
)
async def terminal_cancel_account_controller(
    request: Request,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    redis: Annotated[Redis, Depends(redis_getter)],
) -> JSONResponse:
    """
    Logically cancel user account and immediately invalidate all terminal sessions.
    """
    token = request.headers.get("Authorization", "").strip()
    if not token:
        raise CustomException(msg="缺少认证令牌")  # "Missing authentication token"
    if token.startswith("Bearer "):
        token = token.split(" ", 1)[1].strip()
    if not token:
        raise CustomException(msg="认证令牌格式无效")  # "Invalid authentication token format"
    await TerminalLoginService.cancel_account_service(
        db=auth.db,
        redis=redis,
        token=token,
        terminal_user_id=auth.user.id if auth.user else 0,
    )
    return SuccessResponse(msg="注销成功")  # "Account cancelled successfully"


@TerminalAuthRouter.post(
    "/phone/bind",
    summary="绑定手机号（预留）",  # "Bind phone number (placeholder)"
    description="后续对接微信 getPhoneNumber 与 phonenumber.getPhoneNumber",  # Future: connect to WeChat phone APIs
)
async def terminal_phone_bind_placeholder_controller(
    _auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Placeholder: bind phone number, to be implemented later.
    """
    await TerminalPhoneBindPlaceholder.bind_phone_not_implemented()


@TerminalProfileRouter.get(
    "/me",
    summary="当前终端用户资料",  # "Current terminal user profile"
    response_model=ResponseSchema[TerminalProfileOutSchema],
)
async def terminal_profile_me_get_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Get current terminal (app) user's profile info.
    """
    data = await TerminalUserProfileService.get_profile_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")  # "Query successful"


@TerminalProfileRouter.get(
    "/dashboard",
    summary="终端首页统计看板",  # "Terminal home statistics dashboard"
    response_model=ResponseSchema[TerminalDashboardOutSchema],
)
async def terminal_profile_dashboard_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Get home screen statistics for the terminal user dashboard.
    """
    data = await TerminalUserProfileService.get_dashboard_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")  # "Query successful"


@TerminalProfileRouter.patch(
    "/me",
    summary="更新当前终端用户资料",  # "Update current terminal user's profile"
    response_model=ResponseSchema[TerminalProfileOutSchema],
)
async def terminal_profile_me_patch_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalProfileUpdateSchema,
) -> JSONResponse:
    """
    Update profile info for current terminal user.
    """
    data = await TerminalUserProfileService.update_profile_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="更新成功")  # "Update successful"


@TerminalProfileRouter.post(
    "/avatar",
    summary="上传并更新当前终端用户头像",
    description="一步到位头像上传：上传图片、标准化 URL（反斜杠转正斜杠）、并写入当前用户 avatar_url。",
    response_model=ResponseSchema[dict],
)
async def terminal_profile_avatar_upload_controller(
    file: UploadFile,
    request: Request,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await TerminalUserProfileService.upload_avatar_service(auth=auth, request=request, file=file)
    return SuccessResponse(data=data, msg="头像上传成功")


@TerminalProfileRouter.get(
    "/preference",
    summary="当前终端用户首页空间偏好",  # "Current terminal user home space preferences"
    response_model=ResponseSchema[TerminalHomepagePreferenceSixOutSchema],
)
async def terminal_profile_preference_get_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Get current user's home page (space) preferences.
    """
    data = await TerminalPreferenceService.get_preference_service(auth=auth)
    return SuccessResponse(data=data, msg="查询成功")  # "Query successful"


@TerminalProfileRouter.patch(
    "/preference",
    summary="更新当前终端用户首页空间偏好",  # "Update current terminal user space preferences"
    response_model=ResponseSchema[TerminalHomepagePreferenceSixOutSchema],
)
async def terminal_profile_preference_patch_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    body: TerminalHomepagePreferenceSixUpdateSchema,
) -> JSONResponse:
    """
    Update user's home space preferences.
    """
    data = await TerminalPreferenceService.update_preference_service(auth=auth, data=body)
    return SuccessResponse(data=data, msg="更新成功")  # "Update successful"


@TerminalBehaviorRouter.post(
    "/favorite",
    summary="终端用户收藏行为上报",  # "Terminal user favorite/report behavior"
    response_model=ResponseSchema[dict],
)
async def terminal_behavior_favorite_trigger_controller(
    body: TerminalFavoriteLogTriggerSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Report a "favorite" (e.g., collection/bookmark) action for the terminal user.
    """
    row_id = await TerminalUserLogTriggerService.set_favorite_log_service(auth=auth, data=body)
    return SuccessResponse(data={"log_id": row_id}, msg="上报成功")  # "Reported successfully"


@TerminalBehaviorRouter.post(
    "/play",
    summary="终端用户播放行为上报",  # "Terminal user play/report behavior"
    response_model=ResponseSchema[dict],
)
async def terminal_behavior_play_trigger_controller(
    body: TerminalPlayLogTriggerSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Report a "play" action for the terminal user.
    """
    row_id = await TerminalUserLogTriggerService.set_play_log_service(auth=auth, data=body)
    return SuccessResponse(data={"log_id": row_id}, msg="上报成功")  # "Reported successfully"


@TerminalBehaviorRouter.post(
    "/browse",
    summary="终端用户浏览行为上报",  # "Terminal user browse/report behavior"
    response_model=ResponseSchema[dict],
)
async def terminal_behavior_browse_trigger_controller(
    body: TerminalBrowseLogTriggerSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Report a "browse" action for the terminal user.
    """
    row_id = await TerminalUserLogTriggerService.set_browse_log_service(auth=auth, data=body)
    return SuccessResponse(data={"log_id": row_id}, msg="上报成功")  # "Reported successfully"


@TerminalBehaviorRouter.post(
    "/share",
    summary="终端用户分享行为上报",  # "Terminal user share/report behavior"
    response_model=ResponseSchema[dict],
)
async def terminal_behavior_share_trigger_controller(
    body: TerminalShareLogTriggerSchema,
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    """
    Report a "share" action for the terminal user.
    """
    row_id = await TerminalUserLogTriggerService.set_share_log_service(auth=auth, data=body)
    return SuccessResponse(data={"log_id": row_id}, msg="上报成功")  # "Reported successfully"
