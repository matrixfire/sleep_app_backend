from app.api.v1.module_ym_app_admin.user_manage.domain.behavior_event import (
    BEHAVIOR_BROWSE,
    BEHAVIOR_FAVORITE,
    BEHAVIOR_PLAY,
    BEHAVIOR_SHARE,
    TerminalBehaviorLogEventService,
)
from app.api.v1.module_ym_app_admin.user_manage.schemas.favorite_schema import (
    FavoriteCreateSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.services.favorite_service import (
    TerminalFavoriteService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.history_latest_writer import (
    HistoryLatestWriterService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalBrowseLogTriggerSchema,
    TerminalFavoriteLogTriggerSchema,
    TerminalPlayLogTriggerSchema,
    TerminalShareLogTriggerSchema,
)
from app.core.exceptions import CustomException


class TerminalUserLogTriggerService:
    """终端：行为日志触发写入（收藏/播放/浏览/分享）。"""

    @staticmethod
    def _snapshot(auth: TerminalAuthSchema) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        gender: int | None = None
        try:
            gender = int(auth.user.gender) if auth.user.gender is not None else None
        except (TypeError, ValueError):
            gender = None
        return {
            "username": auth.user.openid[:12] if auth.user.openid else None,
            "nickname": auth.user.nickname,
            "phone": auth.user.phone,
            "gender": gender,
        }

    @classmethod
    async def set_favorite_log_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalFavoriteLogTriggerSchema
    ) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        payload = {
            **cls._snapshot(auth),
            "sound_id": data.sound_id,
            "sound_name": data.sound_name,
            "channel_name": data.channel_name,
            "category_path": data.category_path,
            "action": data.action,
        }
        row_id = await TerminalBehaviorLogEventService.set_behavior_log(
            auth=auth,
            behavior_type=BEHAVIOR_FAVORITE,
            specific_user=auth.user,
            resource_dict=payload,
        )
        # 兼容旧接口：行为上报同时维护收藏状态表
        if int(data.action) == 1:
            await TerminalFavoriteService.favorite_resource_service(
                auth=auth,
                data=FavoriteCreateSchema(
                    resource_type="SOUND",
                    resource_id=str(data.sound_id),
                    resource_title=data.sound_name,
                    resource_cover_url=None,
                ),
            )
        else:
            await TerminalFavoriteService.unfavorite_resource_service(
                auth=auth,
                resource_type="SOUND",
                resource_id=str(data.sound_id),
            )
        return row_id

    @classmethod
    async def set_play_log_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalPlayLogTriggerSchema
    ) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        payload = {
            **cls._snapshot(auth),
            "sound_id": data.sound_id,
            "audio_id": data.audio_id,
            "progress": data.progress,
            "duration": data.duration,
            "sound_name": data.sound_name,
            "channel_name": data.channel_name,
            "category_path": data.category_path,
            "resource_type": data.resource_type,
            "resource_id": data.resource_id,
            "resource_title": data.resource_title,
            "resource_cover_url": data.resource_cover_url,
            "category_code": data.category_code,
        }
        row_id = await TerminalBehaviorLogEventService.set_behavior_log(
            auth=auth,
            behavior_type=BEHAVIOR_PLAY,
            specific_user=auth.user,
            resource_dict=payload,
        )
        await HistoryLatestWriterService.upsert_latest_from_behavior(
            auth=auth, payload=payload, action_type="PLAY"
        )
        return row_id

    @classmethod
    async def set_browse_log_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalBrowseLogTriggerSchema
    ) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        payload = {
            **cls._snapshot(auth),
            "sound_id": data.sound_id,
            "sound_name": data.sound_name,
            "channel_name": data.channel_name,
            "category_path": data.category_path,
            "resource_type": data.resource_type,
            "resource_id": data.resource_id,
            "resource_title": data.resource_title,
            "resource_cover_url": data.resource_cover_url,
            "category_code": data.category_code,
        }
        row_id = await TerminalBehaviorLogEventService.set_behavior_log(
            auth=auth,
            behavior_type=BEHAVIOR_BROWSE,
            specific_user=auth.user,
            resource_dict=payload,
        )
        await HistoryLatestWriterService.upsert_latest_from_behavior(
            auth=auth, payload=payload, action_type="BROWSE"
        )
        return row_id

    @classmethod
    async def set_share_log_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalShareLogTriggerSchema
    ) -> int:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        payload = {
            **cls._snapshot(auth),
            "sound_id": data.sound_id,
            "share_type": data.share_type,
            "sound_name": data.sound_name,
            "channel_name": data.channel_name,
            "category_path": data.category_path,
        }
        return await TerminalBehaviorLogEventService.set_behavior_log(
            auth=auth,
            behavior_type=BEHAVIOR_SHARE,
            specific_user=auth.user,
            resource_dict=payload,
        )
