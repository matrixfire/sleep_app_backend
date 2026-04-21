from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_ym_app_admin.platform_settings.daily_recommend.schema import (
    DailyRecommendOutSchema,
)
from app.api.v1.module_ym_app_admin.platform_settings.daily_recommend.service import (
    DailyRecommendService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import TerminalAuthSchema
from app.common.response import ResponseSchema, SuccessResponse
from app.core.dependencies import db_getter, get_current_terminal_user

DailyRecommendTerminalRouter = APIRouter(
    prefix="/daily-recommend",
    tags=["终端-每日推荐"],
)


@DailyRecommendTerminalRouter.get(
    "/today",
    summary="获取今日随机推荐",
    response_model=ResponseSchema[DailyRecommendOutSchema],
)
async def terminal_daily_recommend_today_controller(
    _auth: Annotated[TerminalAuthSchema, Depends(get_current_terminal_user)],
    db: Annotated[AsyncSession, Depends(db_getter)],
) -> JSONResponse:
    data = await DailyRecommendService.get_today_recommend_service(db=db)
    return SuccessResponse(data=data.model_dump(mode="json"), msg="查询成功")
