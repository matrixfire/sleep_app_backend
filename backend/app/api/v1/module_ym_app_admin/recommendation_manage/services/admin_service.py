from datetime import date

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.recommendation_manage.repositories.recommendation_repository import (
    TerminalRecommendationCRUD,
)
from app.api.v1.module_ym_app_admin.recommendation_manage.schemas.admin_schema import (
    RecommendationCreateSchema,
    RecommendationOutSchema,
    RecommendationQueryParam,
    RecommendationUpdateSchema,
)
from app.core.exceptions import CustomException


class RecommendationAdminService:
    """运营端：每日推荐管理服务。"""

    @staticmethod
    def _to_out(row) -> dict:
        return RecommendationOutSchema.model_validate(row, from_attributes=True).model_dump(mode="json")

    @staticmethod
    def _build_search(search: RecommendationQueryParam | None) -> dict:
        if not search:
            return {"is_deleted": ("eq", 0)}
        out: dict = {"is_deleted": ("eq", 0)}
        for key in ("title", "author", "status", "repeat_mode", "source_id"):
            val = getattr(search, key, None)
            if val is None:
                continue
            if isinstance(val, tuple) and len(val) >= 2 and val[1] in (None, ""):
                continue
            out[key] = val
        if search.date_from is not None:
            out["end_date"] = ("ge", search.date_from)
        if search.date_to is not None:
            out["start_date"] = ("le", search.date_to)
        return out

    @staticmethod
    def _validate_date_range(*, start_date: date, end_date: date) -> None:
        if start_date > end_date:
            raise CustomException(msg="start_date 不能晚于 end_date")

    @classmethod
    async def create_service(cls, *, auth: AuthSchema, data: RecommendationCreateSchema) -> dict:
        cls._validate_date_range(start_date=data.start_date, end_date=data.end_date)
        payload = data.model_dump()
        row = await TerminalRecommendationCRUD(auth).create(payload)
        return cls._to_out(row)

    @classmethod
    async def update_service(
        cls,
        *,
        auth: AuthSchema,
        id: int,
        data: RecommendationUpdateSchema,
    ) -> dict:
        crud = TerminalRecommendationCRUD(auth)
        row = await crud.get_by_id_crud(id)
        if not row or int(row.is_deleted) == 1:
            raise CustomException(msg="推荐不存在")

        patch = data.model_dump(exclude_unset=True)
        next_start = patch.get("start_date", row.start_date)
        next_end = patch.get("end_date", row.end_date)
        cls._validate_date_range(start_date=next_start, end_date=next_end)

        updated = await crud.update(id=id, data=patch)
        return cls._to_out(updated)

    @classmethod
    async def delete_service(cls, *, auth: AuthSchema, id: int) -> None:
        crud = TerminalRecommendationCRUD(auth)
        row = await crud.get_by_id_crud(id)
        if not row or int(row.is_deleted) == 1:
            raise CustomException(msg="推荐不存在")
        await crud.update(id=id, data={"is_deleted": 1})

    @classmethod
    async def list_service(
        cls,
        *,
        auth: AuthSchema,
        search: RecommendationQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        rows = await TerminalRecommendationCRUD(auth).get_list_crud(
            search=cls._build_search(search),
            order_by=order_by or [{"id": "desc"}],
        )
        return [cls._to_out(row) for row in rows]
