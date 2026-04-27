from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.mix_repository import (
    UserMixCRUD,
    UserMixItemCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.user_repository import (
    TerminalUserAdminCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.mix_schema import (
    TerminalMixCreateSchema,
    TerminalMixListOutSchema,
    TerminalMixItemOutSchema,
    TerminalMixListItemSchema,
    TerminalMixOutSchema,
    TerminalMixUpdateSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.services.favorite_enricher_service import (
    FavoriteEnricherService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.request import PaginationService
from app.core.exceptions import CustomException


class TerminalMixService:
    """终端混音空间服务。"""

    MAX_MIX_PER_USER = 50

    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @staticmethod
    def _require_user(auth: TerminalAuthSchema) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        return auth.user.id

    @classmethod
    async def _get_owned_mix_or_raise(cls, *, auth: TerminalAuthSchema, mix_id: int):
        user_id = cls._require_user(auth)
        mix = await UserMixCRUD(cls._to_auth_schema(auth)).get_by_id_crud(mix_id)
        if not mix:
            raise CustomException(msg="混音不存在")
        if int(mix.user_id) != int(user_id):
            raise CustomException(msg="无权访问该混音")
        return mix

    @classmethod
    async def _replace_items(cls, *, auth: TerminalAuthSchema, mix_id: int, items) -> None:
        item_crud = UserMixItemCRUD(cls._to_auth_schema(auth))
        await item_crud.delete_by_mix_id_crud(mix_id)
        for item in items:
            await item_crud.create_item_crud(
                {
                    "mix_id": mix_id,
                    "sound_id": item.sound_id,
                    "volume": item.volume,
                    "pan": item.pan,
                }
            )

    @classmethod
    async def _serialize_mix(cls, *, auth: TerminalAuthSchema, mix) -> dict:
        item_rows = await UserMixItemCRUD(cls._to_auth_schema(auth)).list_by_mix_id_crud(mix.id)
        return TerminalMixOutSchema(
            id=mix.id,
            mix_name=mix.mix_name,
            bg_image=mix.bg_image,
            user_id=mix.user_id,
            items=[
                TerminalMixItemOutSchema(sound_id=row.sound_id, volume=row.volume, pan=row.pan)
                for row in item_rows
            ],
            created_time=mix.created_time,
            updated_time=mix.updated_time,
        ).model_dump(mode="json")

    @classmethod
    async def create_mix_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalMixCreateSchema
    ) -> dict:
        user_id = cls._require_user(auth)
        mix_crud = UserMixCRUD(cls._to_auth_schema(auth))
        mix_count = await mix_crud.count_by_user_id_crud(user_id)
        if mix_count >= cls.MAX_MIX_PER_USER:
            raise CustomException(msg=f"每位用户最多可创建 {cls.MAX_MIX_PER_USER} 个混音作品")
        mix = await mix_crud.create_mix_crud(
            {"mix_name": data.mix_name, "bg_image": data.bg_image, "user_id": user_id}
        )
        await cls._replace_items(auth=auth, mix_id=mix.id, items=data.items)
        mix = await UserMixCRUD(cls._to_auth_schema(auth)).get_by_id_crud(mix.id)
        return await cls._serialize_mix(auth=auth, mix=mix)

    @classmethod
    async def get_mix_list_service(
        cls, *, auth: TerminalAuthSchema, page_no: int, page_size: int
    ) -> dict:
        user_id = cls._require_user(auth)
        mix_rows = await UserMixCRUD(cls._to_auth_schema(auth)).get_list_by_user_id_crud(user_id)
        item_crud = UserMixItemCRUD(cls._to_auth_schema(auth))
        out: list[TerminalMixListItemSchema] = []
        for row in mix_rows:
            items = await item_crud.list_by_mix_id_crud(row.id)
            out.append(
                TerminalMixListItemSchema(
                    id=row.id,
                    mix_name=row.mix_name,
                    bg_image=row.bg_image,
                    item_count=len(items),
                    created_time=row.created_time,
                    updated_time=row.updated_time,
                )
            )
        paged = await PaginationService.paginate(
            [item.model_dump(mode="json") for item in out], page_no=page_no, page_size=page_size
        )
        return TerminalMixListOutSchema.model_validate(paged).model_dump(mode="json")

    @classmethod
    async def get_mix_detail_service(cls, *, auth: TerminalAuthSchema, mix_id: int) -> dict:
        mix = await cls._get_owned_mix_or_raise(auth=auth, mix_id=mix_id)
        out = await cls._serialize_mix(auth=auth, mix=mix)
        out["is_favorite"] = await FavoriteEnricherService.is_favorited(
            auth=auth,
            resource_type="MIX",
            resource_id=str(mix.id),
        )
        return out

    @classmethod
    async def update_mix_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        mix_id: int,
        data: TerminalMixUpdateSchema,
    ) -> dict:
        mix = await cls._get_owned_mix_or_raise(auth=auth, mix_id=mix_id)
        patch = data.model_dump(exclude_unset=True, exclude={"items"})
        mix_crud = UserMixCRUD(cls._to_auth_schema(auth))
        if patch or data.items is not None:
            async with auth.db.begin_nested():
                if patch:
                    mix = await mix_crud.update_mix_crud(mix.id, patch)
                if data.items is not None:
                    await cls._replace_items(auth=auth, mix_id=mix.id, items=data.items)
            mix = await mix_crud.get_by_id_crud(mix.id)
        return await cls._serialize_mix(auth=auth, mix=mix)

    @classmethod
    async def delete_mix_service(cls, *, auth: TerminalAuthSchema, mix_id: int) -> None:
        mix = await cls._get_owned_mix_or_raise(auth=auth, mix_id=mix_id)
        await UserMixItemCRUD(cls._to_auth_schema(auth)).delete_by_mix_id_crud(mix.id)
        await UserMixCRUD(cls._to_auth_schema(auth)).delete_mix_crud(mix.id)


class TerminalMixAdminService:
    """运营端混音只读服务。"""

    @classmethod
    async def get_user_mix_list_service(cls, *, auth: AuthSchema, user_id: int) -> list[dict]:
        user = await TerminalUserAdminCRUD(auth).get_by_id_crud(id=user_id)
        if not user:
            raise CustomException(msg="终端用户不存在")
        mix_rows = await UserMixCRUD(auth).get_list_by_user_id_crud(user_id)
        item_crud = UserMixItemCRUD(auth)
        out: list[dict] = []
        for row in mix_rows:
            items = await item_crud.list_by_mix_id_crud(row.id)
            out.append(
                TerminalMixListItemSchema(
                    id=row.id,
                    mix_name=row.mix_name,
                    bg_image=row.bg_image,
                    item_count=len(items),
                    created_time=row.created_time,
                    updated_time=row.updated_time,
                ).model_dump(mode="json")
            )
        return out
