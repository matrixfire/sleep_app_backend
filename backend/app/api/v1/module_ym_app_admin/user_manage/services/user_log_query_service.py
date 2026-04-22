from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.log_repository import (
    UserBrowseLogCRUD,
    UserFavoriteLogCRUD,
    UserLoginLogCRUD,
    UserPlayLogCRUD,
    UserShareLogCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.user_repository import (
    TerminalUserAdminCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalBrowseLogOutSchema,
    TerminalBrowseLogQueryParam,
    TerminalFavoriteLogOutSchema,
    TerminalFavoriteLogQueryParam,
    TerminalLoginLogOutSchema,
    TerminalLoginLogQueryParam,
    TerminalPlayLogOutSchema,
    TerminalPlayLogQueryParam,
    TerminalShareLogOutSchema,
    TerminalShareLogQueryParam,
)
from app.core.exceptions import CustomException


class TerminalUserLogService:
    """运营端：终端用户行为日志查询（收藏/播放/浏览/分享/登录）。"""

    @classmethod
    async def _ensure_user_exists(cls, *, auth: AuthSchema, user_id: int) -> None:
        user = await TerminalUserAdminCRUD(auth).get_by_id_crud(id=user_id)
        if not user:
            raise CustomException(msg="终端用户不存在")

    @classmethod
    async def get_favorite_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalFavoriteLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserFavoriteLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [
            TerminalFavoriteLogOutSchema.model_validate(obj).model_dump(mode="json")
            for obj in rows
        ]

    @classmethod
    async def get_play_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalPlayLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserPlayLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [TerminalPlayLogOutSchema.model_validate(obj).model_dump(mode="json") for obj in rows]

    @classmethod
    async def get_browse_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalBrowseLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserBrowseLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [
            TerminalBrowseLogOutSchema.model_validate(obj).model_dump(mode="json")
            for obj in rows
        ]

    @classmethod
    async def get_share_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalShareLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserShareLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [TerminalShareLogOutSchema.model_validate(obj).model_dump(mode="json") for obj in rows]

    @classmethod
    async def get_login_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalLoginLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserLoginLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [TerminalLoginLogOutSchema.model_validate(obj).model_dump(mode="json") for obj in rows]
