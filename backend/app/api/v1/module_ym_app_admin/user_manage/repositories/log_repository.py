from collections.abc import Sequence
from typing import Any

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.favorite import UserFavoriteModel
from app.api.v1.module_ym_app_admin.user_manage.models.log import (
    UserBrowseLogModel,
    UserFavoriteLogModel,
    UserLoginLogModel,
    UserPlayLogModel,
    UserShareLogModel,
)
from app.core.base_crud import CRUDBase


class _BaseLogCRUD(CRUDBase[Any, Any, Any]):
    """用户行为记录基础查询（仅管理端只读查询）。"""

    def __init__(self, model: type, auth: AuthSchema) -> None:
        super().__init__(model=model, auth=auth)

    async def get_list_crud(
        self,
        search: dict | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> Sequence[Any]:
        return await self.list(search=search, order_by=order_by)


class UserFavoriteCurrentCRUD(_BaseLogCRUD):
    """当前收藏记录（user_favorite）。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserFavoriteModel, auth=auth)


class UserFavoriteLogCRUD(_BaseLogCRUD):
    """收藏行为日志（user_favorite_log）。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserFavoriteLogModel, auth=auth)


class UserPlayLogCRUD(_BaseLogCRUD):
    """播放行为日志（user_play_log）。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserPlayLogModel, auth=auth)


class UserBrowseLogCRUD(_BaseLogCRUD):
    """浏览行为日志（user_browse_log）。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserBrowseLogModel, auth=auth)


class UserShareLogCRUD(_BaseLogCRUD):
    """分享行为日志（user_share_log）。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserShareLogModel, auth=auth)


class UserLoginLogCRUD(_BaseLogCRUD):
    """登录记录（user_login_log）。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserLoginLogModel, auth=auth)
