from app.api.v1.module_ym_app_admin.recommendation_manage.api.admin_api import (
    RecommendationAdminRouter,
)
from app.api.v1.module_ym_app_admin.recommendation_manage.api.client_api import (
    RecommendationClientRouter,
)

__all__ = ["RecommendationAdminRouter", "RecommendationClientRouter"]
