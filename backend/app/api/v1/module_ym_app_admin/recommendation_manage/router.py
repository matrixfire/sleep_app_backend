from fastapi import APIRouter

from app.api.v1.module_ym_app_admin.recommendation_manage.api import (
    RecommendationAdminRouter,
    RecommendationClientRouter,
)

terminal_recommendation_router = APIRouter(prefix="/terminal")
terminal_recommendation_router.include_router(RecommendationAdminRouter)
terminal_recommendation_router.include_router(RecommendationClientRouter)
