from collections.abc import Sequence

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.history_latest import UserHistoryLatestModel
from app.core.base_crud import CRUDBase


class UserHistoryLatestCRUD(CRUDBase[UserHistoryLatestModel, dict, dict]):
    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=UserHistoryLatestModel, auth=auth)

    async def get_by_user_resource(
        self, *, user_id: int, resource_type: str, resource_id: str
    ) -> UserHistoryLatestModel | None:
        return await self.get(
            preload=[],
            user_id=user_id,
            resource_type=resource_type,
            resource_id=resource_id,
        )

    async def upsert_latest(self, payload: dict) -> UserHistoryLatestModel:
        current = await self.get_by_user_resource(
            user_id=int(payload["user_id"]),
            resource_type=str(payload["resource_type"]),
            resource_id=str(payload["resource_id"]),
        )
        if current:
            return await self.update(
                id=int(current.id),
                data={
                    "resource_title": payload.get("resource_title"),
                    "resource_cover_url": payload.get("resource_cover_url"),
                    "category_code": payload.get("category_code"),
                    "last_action_type": payload.get("last_action_type"),
                    "last_action_time": payload.get("last_action_time"),
                    "last_play_progress": payload.get("last_play_progress"),
                    "last_play_duration": payload.get("last_play_duration"),
                },
            )
        return await self.create(payload)

    async def list_by_user(
        self,
        *,
        user_id: int,
        action_type: str | None = None,
        resource_type: str | None = None,
        category_code: str | None = None,
    ) -> Sequence[UserHistoryLatestModel]:
        search: dict = {"user_id": ("eq", user_id)}
        if action_type:
            search["last_action_type"] = ("eq", action_type)
        if resource_type:
            search["resource_type"] = ("eq", resource_type)
        if category_code:
            search["category_code"] = ("eq", category_code)
        return await self.list(search=search, order_by=[{"last_action_time": "desc"}], preload=[])

    async def delete_by_user(self, *, user_id: int) -> None:
        rows = await self.list(
            search={"user_id": ("eq", user_id)},
            order_by=[{"id": "desc"}],
            preload=[],
        )
        if not rows:
            return
        await self.delete(ids=[int(row.id) for row in rows])

    async def delete_by_filter(
        self,
        *,
        user_id: int,
        action_type: str | None = None,
        resource_type: str | None = None,
        resource_id: str | None = None,
    ) -> None:
        search: dict = {"user_id": ("eq", user_id)}
        if action_type:
            search["last_action_type"] = ("eq", action_type)
        if resource_type:
            search["resource_type"] = ("eq", resource_type)
        if resource_id:
            search["resource_id"] = ("eq", resource_id)
        rows = await self.list(search=search, order_by=[{"id": "desc"}], preload=[])
        if not rows:
            return
        await self.delete(ids=[int(row.id) for row in rows])
