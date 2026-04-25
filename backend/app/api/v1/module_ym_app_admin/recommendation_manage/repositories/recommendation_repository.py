from collections.abc import Sequence
from datetime import date

from sqlalchemy import and_, func, or_, select

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.recommendation_manage.models.recommendation import (
    TerminalRecommendationModel,
)
from app.core.base_crud import CRUDBase


class TerminalRecommendationCRUD(CRUDBase[TerminalRecommendationModel, dict, dict]):
    """运营端推荐管理 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=TerminalRecommendationModel, auth=auth)

    async def get_by_id_crud(self, id: int) -> TerminalRecommendationModel | None:
        return await self.get(id=id, preload=[])

    async def get_list_crud(
        self,
        search: dict | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> Sequence[TerminalRecommendationModel]:
        return await self.list(search=search, order_by=order_by)


class TerminalRecommendationClientRepository:
    """终端推荐读取仓储。"""

    @staticmethod
    async def get_today_effective_one(
        *,
        auth: AuthSchema,
        current_date: date,
    ) -> TerminalRecommendationModel | None:
        model = TerminalRecommendationModel
        span_days = func.datediff(model.end_date, model.start_date)
        stmt = (
            select(model)
            .where(
                model.status == 1,
                model.is_deleted == 0,
                model.start_date <= current_date,
                model.end_date >= current_date,
                or_(
                    model.repeat_mode == 1,
                    and_(
                        model.repeat_mode == 2,
                        func.mod(func.datediff(current_date, model.start_date), 2) == 0,
                    ),
                ),
            )
            .order_by(span_days.asc(), model.sort_weight.asc(), model.id.desc())
        )
        result = await auth.db.execute(stmt)
        return result.scalars().first()
