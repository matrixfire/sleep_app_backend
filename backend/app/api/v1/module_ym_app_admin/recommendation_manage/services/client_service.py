from datetime import date

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.recommendation_manage.repositories.recommendation_repository import (
    TerminalRecommendationClientRepository,
)
from app.api.v1.module_ym_app_admin.recommendation_manage.schemas.client_schema import (
    RecommendationTodayOutSchema,
)


class RecommendationClientService:
    """终端：今日推荐服务。"""

    @classmethod
    async def get_today_service(
        cls,
        *,
        auth: AuthSchema,
        current_date: date | None = None,
    ) -> dict | None:
        today = current_date or date.today()
        row = await TerminalRecommendationClientRepository.get_today_effective_one(
            auth=auth,
            current_date=today,
        )
        if not row:
            return None
        return RecommendationTodayOutSchema(
            id=row.id,
            title=row.title,
            author=row.author,
            summary=row.summary,
            background_image_url=row.background_image_url,
            source_id=row.source_id,
            effect_date=today,
        ).model_dump(mode="json")
