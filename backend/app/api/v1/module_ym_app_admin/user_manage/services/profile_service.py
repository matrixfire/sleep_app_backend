from fastapi import Request, UploadFile

from app.api.v1.module_common.file.service import FileService
from app.api.v1.module_ym_app_admin.user_manage.services.dashboard_stats_service import (
    TerminalDashboardStatsService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.preference_service import (
    TerminalPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.user_repository import (
    TerminalUserCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalHomepagePreferenceSixUpdateSchema,
    TerminalPreferenceUpdateSchema,
    TerminalProfileOutSchema,
    TerminalProfileUpdateSchema,
)
from app.core.exceptions import CustomException

AVATAR_MAX_SIZE_BYTES = 2 * 1024 * 1024


class TerminalUserProfileService:
    """终端用户资料（仅本人）"""

    @staticmethod
    async def _validate_avatar_file_size(file: UploadFile) -> None:
        if not file:
            raise CustomException(msg="请选择要上传的文件", status_code=400)

        if file.size is not None:
            if file.size > AVATAR_MAX_SIZE_BYTES:
                raise CustomException(msg="头像文件大小不能超过2MB", status_code=400)
            return

        # 某些客户端不会提供 size，读取前 2MB+1 进行兜底校验后回退游标
        content = await file.read(AVATAR_MAX_SIZE_BYTES + 1)
        await file.seek(0)
        if len(content) > AVATAR_MAX_SIZE_BYTES:
            raise CustomException(msg="头像文件大小不能超过2MB", status_code=400)

    @classmethod
    async def get_dashboard_service(cls, *, auth: TerminalAuthSchema) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        return await TerminalDashboardStatsService.build_dashboard_for_user(db=auth.db, user=auth.user)

    @classmethod
    async def get_profile_service(cls, *, auth: TerminalAuthSchema) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        # mode="json"：把 date/datetime 转成字符串，避免 SuccessResponse -> json.dumps 报错
        return TerminalProfileOutSchema.model_validate(auth.user).model_dump(mode="json")

    @classmethod
    async def update_profile_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        data: TerminalProfileUpdateSchema,
    ) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        user = await TerminalUserCRUD(auth).update(id=auth.user.id, data=data)
        return TerminalProfileOutSchema.model_validate(user).model_dump(mode="json")

    @classmethod
    async def upload_avatar_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        request: Request,
        file: UploadFile,
    ) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        await cls._validate_avatar_file_size(file)

        result_dict = await FileService.upload_image_service(base_url=str(request.base_url), file=file)
        file_url = str(result_dict.get("file_url") or "")
        avatar_url = file_url.replace("\\", "/")

        await TerminalUserCRUD(auth).update(id=auth.user.id, data={"avatar_url": avatar_url})
        return {"avatar_url": avatar_url}

    @classmethod
    async def get_preference_service(cls, *, auth: TerminalAuthSchema) -> dict:
        return await TerminalPreferenceService.get_preference_service(auth=auth)

    @classmethod
    async def update_preference_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        data: TerminalHomepagePreferenceSixUpdateSchema | TerminalPreferenceUpdateSchema,
    ) -> dict:
        return await TerminalPreferenceService.update_preference_service(auth=auth, data=data)


class TerminalPhoneBindPlaceholder:
    """
    预留：微信小程序手机号绑定（getPhoneNumber）。

    后续实现步骤概要：
    1. 小程序 button open-type=getPhoneNumber 拿到 code；
    2. 后端调用微信 phonenumber.getPhoneNumber；
    3. 校验当前终端登录态后写入 TerminalUserModel.phone。
    """

    @classmethod
    async def bind_phone_not_implemented(cls, **_kwargs: object) -> None:
        raise CustomException(
            msg="手机号绑定功能尚未开放，敬请期待",
            data={"doc": "TerminalPhoneBindPlaceholder.bind_phone_not_implemented"},
        )
