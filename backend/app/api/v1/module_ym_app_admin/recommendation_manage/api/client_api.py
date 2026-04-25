from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.recommendation_manage.schemas.client_schema import (
    RecommendationTodayOutSchema,
)
from app.api.v1.module_ym_app_admin.recommendation_manage.services.client_service import (
    RecommendationClientService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import get_current_terminal_user

RecommendationClientRouter = APIRouter(prefix="/recommendation", tags=["终端-推荐"])


@RecommendationClientRouter.get(
    "/today",
    summary="获取今日推荐",
    response_model=ResponseSchema[RecommendationTodayOutSchema | None],
)
async def recommendation_today_controller(
    auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
) -> JSONResponse:
    data = await RecommendationClientService.get_today_service(
        auth=AuthSchema(db=auth.db, check_data_scope=False)
    )
    return SuccessResponse(data=data, msg="查询成功")
