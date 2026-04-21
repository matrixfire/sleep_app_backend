import json
import uuid
from collections.abc import Sequence
from datetime import datetime, timedelta

from fastapi import Request
from redis.asyncio.client import Redis
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_system.auth.schema import (
    AuthSchema,
    JWTOutSchema,
    JWTPayloadSchema,
    LogoutPayloadSchema,
    RefreshTokenPayloadSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.crud import (
    TerminalUserAdminCRUD,
    TerminalUserCRUD,
    UserPreferenceCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.login_log_query import (
    fetch_latest_login_meta_by_user_ids,
    fetch_latest_os_by_user_ids,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.terminal_presence import (
    batch_terminal_users_online,
    register_terminal_session,
    snapshot_online_terminal_user_ids,
    unregister_terminal_session,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.log_crud import (
    UserBrowseLogCRUD,
    UserFavoriteLogCRUD,
    UserLoginLogCRUD,
    UserPlayLogCRUD,
    UserShareLogCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.log_event_service import (
    BEHAVIOR_BROWSE,
    BEHAVIOR_FAVORITE,
    BEHAVIOR_LOGIN,
    BEHAVIOR_PLAY,
    BEHAVIOR_SHARE,
    TerminalBehaviorLogEventService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.model import TerminalUserModel
from app.api.v1.module_ym_app_admin.user_manage.models.record import (
    UserFocusRecordModel,
    UserMeditationRecordModel,
    UserSleepRecordModel,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalBrowseLogTriggerSchema,
    TerminalDashboardFocusCardSchema,
    TerminalDashboardHeaderSchema,
    TerminalDashboardMeditationCardSchema,
    TerminalDashboardOutSchema,
    TerminalDashboardSleepCardSchema,
    TerminalBrowseLogOutSchema,
    TerminalBrowseLogQueryParam,
    TerminalFavoriteLogTriggerSchema,
    TerminalFavoriteLogOutSchema,
    TerminalFavoriteLogQueryParam,
    TerminalLoginLogOutSchema,
    TerminalLoginLogQueryParam,
    TerminalPlayLogOutSchema,
    TerminalPlayLogQueryParam,
    TerminalPlayLogTriggerSchema,
    TerminalProfileOutSchema,
    TerminalProfileUpdateSchema,
    TerminalShareLogTriggerSchema,
    TerminalShareLogOutSchema,
    TerminalShareLogQueryParam,
    TerminalUserAdminOutSchema,
    TerminalUserAdminUpdateSchema,
    TerminalUserCreateSchema,
    TerminalUserDetailBasicInfoSchema,
    TerminalUserDetailBreathUsageSchema,
    TerminalUserDetailFocusUsageSchema,
    TerminalUserDetailFunctionUsageSchema,
    TerminalUserDetailHomepagePreferenceSchema,
    TerminalUserDetailNapUsageSchema,
    TerminalUserDetailOutSchema,
    TerminalUserDetailSleepUsageSchema,
    TerminalUserQueryParam,
)
from app.core.base_schema import BatchSetAvailable
from app.api.v1.module_ym_app_admin.user_manage.terminal.wechat_client import exchange_code_for_openid
from app.common.enums import RedisInitKeyConfig
from app.config.setting import settings
from app.core.exceptions import CustomException
from app.core.logger import log
from app.core.redis_crud import RedisCURD
from app.core.security import create_access_token, decode_access_token


USER_TYPE_TERMINAL = "terminal"


def _terminal_session_sub(session_id: str, terminal_user_id: int) -> str:
    return json.dumps(
        {
            "user_type": USER_TYPE_TERMINAL,
            "session_id": session_id,
            "terminal_user_id": terminal_user_id,
        },
        ensure_ascii=False,
    )


class TerminalLoginService:
    """终端用户：微信登录、token、登出"""

    @classmethod
    async def wechat_login_service(
        cls,
        *,
        request: Request,
        db: AsyncSession,
        redis: Redis,
        js_code: str,
    ) -> JWTOutSchema:
        openid, _sk, unionid = await exchange_code_for_openid(js_code)

        auth = TerminalAuthSchema(db=db, user=None, check_data_scope=False)
        user = await TerminalUserCRUD(auth).get(openid=openid)
        if not user:
            user = await TerminalUserCRUD(auth).create(
                data=TerminalUserCreateSchema(openid=openid, unionid=unionid)
            )
        else:
            if unionid and user.unionid != unionid:
                user = await TerminalUserCRUD(auth).update(id=user.id, data={"unionid": unionid})

        if user.status == "1":
            raise CustomException(msg="账号已被停用")

        session_id = str(uuid.uuid4())
        request.scope["terminal_session_id"] = session_id

        await cls._touch_last_login(db, user.id)
        try:
            await TerminalBehaviorLogEventService.set_behavior_log(
                auth=auth,
                behavior_type=BEHAVIOR_LOGIN,
                specific_user=user,
                resource_dict={
                    "session_id": session_id,
                    "login_type": "miniapp",
                    "ip_address": request.client.host if request.client else None,
                    "login_location": request.headers.get("x-login-location"),
                    "os_info": request.headers.get("user-agent"),
                    "login_time": datetime.now(),
                },
            )
        except Exception as exc:
            # 登录主链路优先，日志写入失败仅记录，不阻断登录成功返回
            log.warning("终端用户登录日志写入失败 terminal_user_id=%s err=%s", user.id, exc)

        access_expires = timedelta(seconds=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        refresh_expires = timedelta(seconds=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
        now = datetime.now()

        sub = _terminal_session_sub(session_id, user.id)
        access_token = create_access_token(
            payload=JWTPayloadSchema(sub=sub, is_refresh=False, exp=now + access_expires)
        )
        refresh_token = create_access_token(
            payload=JWTPayloadSchema(sub=sub, is_refresh=True, exp=now + refresh_expires)
        )

        await RedisCURD(redis).set(
            key=f"{RedisInitKeyConfig.TERMINAL_ACCESS_TOKEN.key}:{session_id}",
            value=access_token,
            expire=int(access_expires.total_seconds()),
        )
        await RedisCURD(redis).set(
            key=f"{RedisInitKeyConfig.TERMINAL_REFRESH_TOKEN.key}:{session_id}",
            value=refresh_token,
            expire=int(refresh_expires.total_seconds()),
        )

        await register_terminal_session(redis, user.id, session_id)

        log.info("终端用户登录成功 terminal_user_id=%s openid=%s", user.id, openid)

        return JWTOutSchema(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type=settings.TOKEN_TYPE,
            expires_in=int(access_expires.total_seconds()),
        )

    @classmethod
    async def _touch_last_login(cls, db: AsyncSession, user_id: int) -> None:
        auth = TerminalAuthSchema(db=db, user=None, check_data_scope=False)
        await TerminalUserCRUD(auth).update(
            id=user_id, data={"last_login": datetime.now()}
        )

    @classmethod
    async def refresh_token_service(
        cls,
        *,
        db: AsyncSession,
        redis: Redis,
        refresh: RefreshTokenPayloadSchema,
    ) -> JWTOutSchema:
        payload = decode_access_token(token=refresh.refresh_token)
        if not payload.is_refresh:
            raise CustomException(msg="非法凭证，请传入刷新令牌")

        session_info = json.loads(payload.sub)
        if session_info.get("user_type") != USER_TYPE_TERMINAL:
            raise CustomException(msg="请使用终端用户刷新令牌")

        session_id = session_info.get("session_id")
        terminal_user_id = session_info.get("terminal_user_id")
        if not session_id or not terminal_user_id:
            raise CustomException(msg="非法凭证,无法获取会话编号或用户ID")

        auth = TerminalAuthSchema(db=db, user=None, check_data_scope=False)
        user = await TerminalUserCRUD(auth).get(id=terminal_user_id)
        if not user:
            raise CustomException(msg="刷新失败，用户不存在")
        if user.status == "1":
            raise CustomException(msg="账号已被停用")

        access_expires = timedelta(seconds=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        refresh_expires = timedelta(seconds=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
        now = datetime.now()
        sub = _terminal_session_sub(session_id, user.id)

        access_token = create_access_token(
            payload=JWTPayloadSchema(sub=sub, is_refresh=False, exp=now + access_expires)
        )
        refresh_new = create_access_token(
            payload=JWTPayloadSchema(sub=sub, is_refresh=True, exp=now + refresh_expires)
        )

        await RedisCURD(redis).set(
            key=f"{RedisInitKeyConfig.TERMINAL_ACCESS_TOKEN.key}:{session_id}",
            value=access_token,
            expire=int(access_expires.total_seconds()),
        )
        await RedisCURD(redis).set(
            key=f"{RedisInitKeyConfig.TERMINAL_REFRESH_TOKEN.key}:{session_id}",
            value=refresh_new,
            expire=int(refresh_expires.total_seconds()),
        )

        return JWTOutSchema(
            access_token=access_token,
            refresh_token=refresh_new,
            token_type=settings.TOKEN_TYPE,
            expires_in=int(access_expires.total_seconds()),
        )

    @classmethod
    async def logout_service(cls, *, redis: Redis, token: LogoutPayloadSchema) -> bool:
        payload = decode_access_token(token=token.token)
        session_info = json.loads(payload.sub)
        if session_info.get("user_type") != USER_TYPE_TERMINAL:
            raise CustomException(msg="请使用终端用户令牌退出")

        session_id = session_info.get("session_id")
        if not session_id:
            raise CustomException(msg="非法凭证,无法获取会话编号")

        await RedisCURD(redis).delete(
            f"{RedisInitKeyConfig.TERMINAL_ACCESS_TOKEN.key}:{session_id}",
            f"{RedisInitKeyConfig.TERMINAL_REFRESH_TOKEN.key}:{session_id}",
        )
        terminal_user_id = session_info.get("terminal_user_id")
        if terminal_user_id:
            await unregister_terminal_session(redis, int(terminal_user_id), session_id)
        log.info("终端用户退出 session_id=%s", session_id)
        return True


class TerminalUserManageService:
    """运营端：终端用户列表（需 module_terminal:user:query）"""

    @staticmethod
    def _flag(v: object | None) -> bool:
        if v is None:
            return False
        if isinstance(v, bool):
            return v
        if isinstance(v, (int, float)):
            return v != 0
        return str(v).strip() not in ("", "0", "false", "False", "none", "None")

    @staticmethod
    def _status_text(status: str | None) -> str:
        return "停用" if status == "1" else "启用"

    @staticmethod
    def _gender_text(gender: str | None) -> str | None:
        mapping = {"0": "未知", "1": "男", "2": "女"}
        return mapping.get(gender or "")

    @staticmethod
    def _register_source_text(register_source: str | None) -> str | None:
        mapping = {"miniprogram": "小程序", "app": "APP"}
        return mapping.get((register_source or "").lower())

    @staticmethod
    def _terminal_admin_search_base(
        search: TerminalUserQueryParam | None,
    ) -> dict:
        """构建 terminal_user 表可查询字段（排除 online_status）。"""
        if not search:
            return {}
        keys = (
            "openid",
            "nickname",
            "phone",
            "unionid",
            "status",
            "created_time",
            "updated_time",
            "last_login",
        )
        out: dict = {}
        for key in keys:
            if not hasattr(search, key):
                continue
            val = getattr(search, key)
            if val is None:
                continue
            if isinstance(val, tuple) and len(val) >= 2 and val[1] in (None, ""):
                continue
            out[key] = val
        return out

    @classmethod
    async def _enrich_terminal_admin_rows(
        cls,
        *,
        auth: AuthSchema,
        redis: Redis,
        rows: Sequence[TerminalUserModel],
    ) -> list[dict]:
        ids = [obj.id for obj in rows]
        os_map = await fetch_latest_os_by_user_ids(auth.db, ids)
        online_map = await batch_terminal_users_online(redis, ids)
        result: list[dict] = []
        for obj in rows:
            row = TerminalUserAdminOutSchema.model_validate(obj).model_dump(mode="json")
            row["member_account"] = row.get("uuid") or ""
            row["os_info"] = os_map.get(obj.id)
            row["is_online"] = online_map.get(obj.id, False)
            result.append(row)
        return result

    @classmethod
    async def _build_terminal_user_detail(
        cls,
        *,
        auth: AuthSchema,
        redis: Redis,
        user: TerminalUserModel,
    ) -> dict:
        pref = await UserPreferenceCRUD(auth).get_by_user_id_crud(user.id)
        login_meta = (await fetch_latest_login_meta_by_user_ids(auth.db, [user.id])).get(user.id, {})
        online = (await batch_terminal_users_online(redis, [user.id])).get(user.id, False)

        basic = TerminalUserDetailBasicInfoSchema(
            id=user.id,
            member_account=user.uuid or "",
            nickname=user.nickname,
            gender=user.gender,
            gender_text=cls._gender_text(user.gender),
            phone=user.phone,
            register_source=user.register_source,
            register_source_text=cls._register_source_text(user.register_source),
            birthday=user.birthday,
            register_time=user.created_time,
            last_login_time=login_meta.get("login_time") or user.last_login,
            last_login_location=login_meta.get("login_location"),  # type: ignore[arg-type]
            register_location=None,
            status=user.status,
            status_text=cls._status_text(user.status),
            avatar_url=user.avatar_url,
            os_info=login_meta.get("os_info"),  # type: ignore[arg-type]
            is_online=online,
        )

        homepage = TerminalUserDetailHomepagePreferenceSchema(
            home_background_image=None,
            selected_sound_id=getattr(pref, "pref_sound_id", None),
            selected_sound_name=None,
            sleep_enabled=cls._flag(getattr(pref, "is_sleep_on", None)),
            nap_enabled=cls._flag(getattr(pref, "is_nap_on", None)),
            focus_enabled=cls._flag(getattr(pref, "is_focus_on", None)),
            breath_enabled=cls._flag(getattr(pref, "is_breath_on", None)),
            meditation_enabled=cls._flag(getattr(pref, "is_meditation_on", None)),
            mix_play_enabled=cls._flag(getattr(pref, "is_mix_play_on", None)),
        )

        function_usage = TerminalUserDetailFunctionUsageSchema(
            sleep=TerminalUserDetailSleepUsageSchema(
                alarm_enabled=bool(getattr(pref, "sleep_alarm_url", None)),
                alarm_url=getattr(pref, "sleep_alarm_url", None),
                vibration_enabled=cls._flag(getattr(pref, "is_sleep_vibrate_on", None)),
                volume=getattr(pref, "sleep_volume", None),
                wake_url=getattr(pref, "sleep_wake_url", None),
                auto_play=cls._flag(getattr(pref, "is_sleep_auto_play", None)),
            ),
            nap=TerminalUserDetailNapUsageSchema(
                alarm_enabled=bool(getattr(pref, "nap_alarm_url", None)),
                alarm_url=getattr(pref, "nap_alarm_url", None),
                vibration_enabled=cls._flag(getattr(pref, "is_nap_vibrate_on", None)),
                volume=getattr(pref, "nap_volume", None),
                sound_url=getattr(pref, "nap_sound_url", None),
                auto_play=cls._flag(getattr(pref, "is_nap_auto_play", None)),
            ),
            focus=TerminalUserDetailFocusUsageSchema(
                duration_minutes=getattr(pref, "focus_duration", None),
                tag_ids=getattr(pref, "focus_tag_ids", None),
                mode=getattr(pref, "focus_mode", None),
                short_rest_minutes=getattr(pref, "tomato_short_rest", None),
                long_rest_minutes=getattr(pref, "tomato_long_rest", None),
                music_url=getattr(pref, "focus_music_url", None),
            ),
            breath=TerminalUserDetailBreathUsageSchema(
                duration_minutes=getattr(pref, "breath_duration", None),
                sound_enabled=cls._flag(getattr(pref, "is_breath_sound_on", None)),
                vibration_enabled=cls._flag(getattr(pref, "is_breath_vibrate_on", None)),
                sound_url=getattr(pref, "breath_sound_url", None),
                mode=None,
            ),
        )

        detail = TerminalUserDetailOutSchema(
            basic_info=basic,
            homepage_preference=homepage,
            function_usage=function_usage,
        )
        return detail.model_dump(mode="json")

    @classmethod
    async def get_terminal_user_list_service(
        cls,
        *,
        auth: AuthSchema,
        redis: Redis,
        search: TerminalUserQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        search_dict = cls._terminal_admin_search_base(search)
        online_raw = getattr(search, "online_status", None) if search else None
        if online_raw == "1":
            online_ids = await snapshot_online_terminal_user_ids(redis)
            if not online_ids:
                return []
            search_dict["id"] = ("in", online_ids)
        elif online_raw == "0":
            online_ids = await snapshot_online_terminal_user_ids(redis)
            if online_ids:
                search_dict["id"] = ("not in", online_ids)

        rows = await TerminalUserAdminCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return await cls._enrich_terminal_admin_rows(auth=auth, redis=redis, rows=rows)

    @classmethod
    async def get_terminal_user_detail_service(
        cls, *, auth: AuthSchema, redis: Redis, id: int
    ) -> dict:
        user = await TerminalUserAdminCRUD(auth).get_by_id_crud(id=id)
        if not user:
            raise CustomException(msg="终端用户不存在")
        return await cls._build_terminal_user_detail(auth=auth, redis=redis, user=user)

    @classmethod
    async def update_terminal_user_service(
        cls,
        *,
        auth: AuthSchema,
        redis: Redis,
        id: int,
        data: TerminalUserAdminUpdateSchema,
    ) -> dict:
        user = await TerminalUserAdminCRUD(auth).get_by_id_crud(id=id)
        if not user:
            raise CustomException(msg="终端用户不存在")
        if data.unionid is not None and data.unionid != user.unionid:
            dup = await TerminalUserAdminCRUD(auth).get_list_crud(
                search={"unionid": ("eq", data.unionid)},
                order_by=[{"id": "asc"}],
            )
            if any(row.id != id for row in dup):
                raise CustomException(msg="该 unionid 已被其他终端用户占用")
        updated = await TerminalUserAdminCRUD(auth).update(id=id, data=data)
        rows = await cls._enrich_terminal_admin_rows(auth=auth, redis=redis, rows=[updated])
        return rows[0]

    @classmethod
    async def delete_terminal_user_service(cls, *, auth: AuthSchema, ids: list[int]) -> None:
        if len(ids) < 1:
            raise CustomException(msg="删除对象不能为空")
        crud = TerminalUserAdminCRUD(auth)
        for uid in ids:
            u = await crud.get_by_id_crud(id=uid)
            if not u:
                raise CustomException(msg="终端用户不存在")
            if u.status == "0":
                raise CustomException(msg="终端用户已启用，请先停用再删除")
        await crud.delete(ids=ids)

    @classmethod
    async def set_terminal_user_available_service(
        cls, *, auth: AuthSchema, data: BatchSetAvailable
    ) -> None:
        if data.status not in ("0", "1"):
            raise CustomException(msg="状态取值无效，应为 0（启用）或 1（停用）")
        if not data.ids:
            raise CustomException(msg="ID 列表不能为空")
        crud = TerminalUserAdminCRUD(auth)
        for uid in data.ids:
            u = await crud.get_by_id_crud(id=uid)
            if not u:
                raise CustomException(msg=f"终端用户 ID {uid} 不存在")
        await crud.set_available_crud(ids=data.ids, status=data.status)


class TerminalUserLogService:
    """运营端：终端用户行为日志查询（收藏/播放/浏览/分享/登录）。"""

    @classmethod
    async def _ensure_user_exists(cls, *, auth: AuthSchema, user_id: int) -> None:
        user = await TerminalUserAdminCRUD(auth).get_by_id_crud(id=user_id)
        if not user:
            raise CustomException(msg="终端用户不存在")

    @classmethod
    async def get_favorite_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalFavoriteLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserFavoriteLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [
            TerminalFavoriteLogOutSchema.model_validate(obj).model_dump(mode="json")
            for obj in rows
        ]

    @classmethod
    async def get_play_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalPlayLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserPlayLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [TerminalPlayLogOutSchema.model_validate(obj).model_dump(mode="json") for obj in rows]

    @classmethod
    async def get_browse_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalBrowseLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserBrowseLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [
            TerminalBrowseLogOutSchema.model_validate(obj).model_dump(mode="json")
            for obj in rows
        ]

    @classmethod
    async def get_share_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalShareLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserShareLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [TerminalShareLogOutSchema.model_validate(obj).model_dump(mode="json") for obj in rows]

    @classmethod
    async def get_login_log_list_service(
        cls,
        *,
        auth: AuthSchema,
        user_id: int,
        search: TerminalLoginLogQueryParam | None = None,
        order_by: list[dict[str, str]] | None = None,
    ) -> list[dict]:
        await cls._ensure_user_exists(auth=auth, user_id=user_id)
        search_dict = dict(search.__dict__) if search else {}
        search_dict["user_id"] = ("eq", user_id)
        rows = await UserLoginLogCRUD(auth).get_list_crud(
            search=search_dict or None,
            order_by=order_by,
        )
        return [TerminalLoginLogOutSchema.model_validate(obj).model_dump(mode="json") for obj in rows]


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
        return await TerminalBehaviorLogEventService.set_behavior_log(
            auth=auth,
            behavior_type=BEHAVIOR_FAVORITE,
            specific_user=auth.user,
            resource_dict=payload,
        )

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
        }
        return await TerminalBehaviorLogEventService.set_behavior_log(
            auth=auth,
            behavior_type=BEHAVIOR_PLAY,
            specific_user=auth.user,
            resource_dict=payload,
        )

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
        }
        return await TerminalBehaviorLogEventService.set_behavior_log(
            auth=auth,
            behavior_type=BEHAVIOR_BROWSE,
            specific_user=auth.user,
            resource_dict=payload,
        )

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


class TerminalUserProfileService:
    """终端用户资料（仅本人）"""

    @staticmethod
    def _minutes(seconds: int | None) -> int:
        if not seconds or seconds <= 0:
            return 0
        return int(round(seconds / 60))

    @classmethod
    async def _sleep_card(cls, *, auth: TerminalAuthSchema) -> TerminalDashboardSleepCardSchema:
        assert auth.user is not None
        stmt = select(
            func.coalesce(func.sum(UserSleepRecordModel.real_duration), 0),
            func.coalesce(func.avg(UserSleepRecordModel.real_duration), 0),
            func.coalesce(func.avg(UserSleepRecordModel.score), 0),
        ).where(UserSleepRecordModel.user_id == auth.user.id)
        total_seconds, avg_seconds, avg_score = (await auth.db.execute(stmt)).one()
        return TerminalDashboardSleepCardSchema(
            avg_minutes=cls._minutes(int(avg_seconds or 0)),
            avg_quality=int(round(float(avg_score or 0))),
            total_minutes=cls._minutes(int(total_seconds or 0)),
        )

    @classmethod
    async def _duration_card(
        cls,
        *,
        auth: TerminalAuthSchema,
        model,
        start_field,
    ) -> tuple[int, int, int]:
        assert auth.user is not None
        duration_stmt = select(
            func.coalesce(func.sum(model.real_duration), 0),
            func.coalesce(func.avg(model.real_duration), 0),
            func.count(model.id),
        ).where(model.user_id == auth.user.id)
        total_seconds, avg_seconds, total_count = (await auth.db.execute(duration_stmt)).one()

        active_days_stmt = select(func.count(func.distinct(func.date(start_field)))).where(
            model.user_id == auth.user.id
        )
        active_days = (await auth.db.execute(active_days_stmt)).scalar_one()
        avg_count = int(round(total_count / active_days)) if active_days else 0
        return cls._minutes(int(total_seconds or 0)), cls._minutes(int(avg_seconds or 0)), avg_count

    @classmethod
    async def get_dashboard_service(cls, *, auth: TerminalAuthSchema) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)

        days_with_mf = 1
        if auth.user.created_time:
            delta_days = (datetime.now().date() - auth.user.created_time.date()).days
            days_with_mf = max(delta_days + 1, 1)

        header = TerminalDashboardHeaderSchema(
            nickname=auth.user.nickname or "MF用户",
            avatar_url=auth.user.avatar_url,
            days_with_mf=days_with_mf,
        )
        sleep = await cls._sleep_card(auth=auth)

        meditation_total, meditation_avg, meditation_avg_count = await cls._duration_card(
            auth=auth,
            model=UserMeditationRecordModel,
            start_field=UserMeditationRecordModel.meditation_start,
        )
        meditation = TerminalDashboardMeditationCardSchema(
            avg_minutes=meditation_avg,
            avg_count=meditation_avg_count,
            total_minutes=meditation_total,
        )

        focus_total, focus_avg, focus_avg_count = await cls._duration_card(
            auth=auth,
            model=UserFocusRecordModel,
            start_field=UserFocusRecordModel.focus_start,
        )
        focus = TerminalDashboardFocusCardSchema(
            avg_minutes=focus_avg,
            avg_count=focus_avg_count,
            total_minutes=focus_total,
        )

        return TerminalDashboardOutSchema(
            header=header,
            sleep=sleep,
            meditation=meditation,
            focus=focus,
        ).model_dump(mode="json")

    @classmethod
    async def get_profile_service(cls, *, auth: TerminalAuthSchema) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        # mode="json"：把 date/datetime 转成字符串，避免 SuccessResponse → json.dumps 报错
        return TerminalProfileOutSchema.model_validate(auth.user).model_dump(mode="json")

    @classmethod
    async def update_profile_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        data: TerminalProfileUpdateSchema,
    ) -> dict:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)
        user = await TerminalUserCRUD(auth).update(id=auth.user.id, data=data)
        return TerminalProfileOutSchema.model_validate(user).model_dump(mode="json")


class TerminalPhoneBindPlaceholder:
    """
    预留：微信小程序手机号绑定（getPhoneNumber）。

    后续实现步骤概要：
    1. 小程序 button open-type=getPhoneNumber 拿到 code；
    2. 后端调用微信 phonenumber.getPhoneNumber；
    3. 校验当前终端登录态后写入 TerminalUserModel.phone。
    """

    @classmethod
    async def bind_phone_not_implemented(cls, **_kwargs: object) -> None:
        raise CustomException(
            msg="手机号绑定功能尚未开放，敬请期待",
            data={"doc": "TerminalPhoneBindPlaceholder.bind_phone_not_implemented"},
        )
