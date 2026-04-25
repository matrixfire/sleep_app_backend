from app.api.v1.module_ym_app_admin.recommendation_manage.schemas.admin_schema import (
    RecommendationCreateSchema,
    RecommendationOutSchema,
    RecommendationQueryParam,
    RecommendationUpdateSchema,
)
from app.api.v1.module_ym_app_admin.recommendation_manage.schemas.client_schema import (
    RecommendationTodayOutSchema,
)

__all__ = [
    "RecommendationCreateSchema",
    "RecommendationUpdateSchema",
    "RecommendationOutSchema",
    "RecommendationQueryParam",
    "RecommendationTodayOutSchema",
]
