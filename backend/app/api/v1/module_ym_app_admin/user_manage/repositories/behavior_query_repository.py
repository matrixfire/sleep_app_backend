from collections.abc import Sequence

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.log import (
    UserBrowseLogModel,
    UserFavoriteLogModel,
    UserPlayLogModel,
)
from app.core.base_crud import CRUDBase


class UserFavoriteHistoryCRUD(CRUDBase[UserFavoriteLogModel, dict, dict]):
    """终端收藏历史查询。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserFavoriteLogModel, auth=auth)

    async def get_by_user_id_crud(self, user_id: int) -> Sequence[UserFavoriteLogModel]:
        return await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"id": "desc"}],
        )


class UserPlayHistoryCRUD(CRUDBase[UserPlayLogModel, dict, dict]):
    """终端播放历史查询。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserPlayLogModel, auth=auth)

    async def get_by_user_id_crud(self, user_id: int) -> Sequence[UserPlayLogModel]:
        return await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"id": "desc"}],
        )


class UserBrowseHistoryCRUD(CRUDBase[UserBrowseLogModel, dict, dict]):
    """终端浏览历史查询。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserBrowseLogModel, auth=auth)

    async def get_by_user_id_crud(self, user_id: int) -> Sequence[UserBrowseLogModel]:
        return await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"id": "desc"}],
        )
