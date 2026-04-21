import random
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_ym_app_admin.platform_settings.daily_recommend.model import (
    DailyRecommendModel,
)
from app.api.v1.module_ym_app_admin.platform_settings.daily_recommend.schema import (
    DailyRecommendOutSchema,
)


class DailyRecommendService:
    _DUMMY_QUOTES: tuple[dict[str, str], ...] = (
        {
            "title": "慢一点，睡得更好",
            "content": "今天不追求完美入睡，只把节奏放慢一点，身体会给你答案。",
            "author": "Sleep App",
            "image": None,
        },
        {
            "title": "把白天留在门外",
            "content": "关灯那一刻，任务结束。你的夜晚只负责恢复能量。",
            "author": "Night Notes",
            "image": None,
        },
        {
            "title": "呼吸是最短的回家路",
            "content": "吸气数四拍，呼气数六拍，重复几轮，心就会慢慢安静。",
            "author": "Daily Calm",
            "image": None,
        },
    )

    @classmethod
    async def get_today_recommend_service(
        cls,
        db: AsyncSession,
        today: date | None = None,
    ) -> DailyRecommendOutSchema:
        current_date = today or date.today()

        stmt = select(DailyRecommendModel).where(
            DailyRecommendModel.status == 1,
            DailyRecommendModel.is_deleted == 0,
            DailyRecommendModel.effect_start_date <= current_date,
            DailyRecommendModel.effect_end_date >= current_date,
        )
        rows = (await db.execute(stmt)).scalars().all()
        if rows:
            picked = random.choice(rows)
            return DailyRecommendOutSchema(
                title=picked.title,
                content=picked.content,
                image=picked.image,
                author=picked.author,
                source="db",
                is_dummy=False,
                effect_date=current_date,
            )

        dummy_item = random.choice(cls._DUMMY_QUOTES)
        return DailyRecommendOutSchema(
            title=dummy_item["title"],
            content=dummy_item["content"],
            image=dummy_item["image"],
            author=dummy_item["author"],
            source="dummy",
            is_dummy=True,
            effect_date=current_date,
        )
