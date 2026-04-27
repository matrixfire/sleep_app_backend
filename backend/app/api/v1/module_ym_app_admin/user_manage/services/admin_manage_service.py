from collections.abc import Sequence
from datetime import datetime

from redis.asyncio.client import Redis

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.domain.login_meta_query import (
    fetch_latest_login_meta_by_user_ids,
    fetch_latest_os_by_user_ids,
)
from app.api.v1.module_ym_app_admin.user_manage.domain.terminal_presence import (
    batch_terminal_users_online,
    snapshot_online_terminal_user_ids,
)
from app.api.v1.module_ym_app_admin.user_manage.services.dashboard_stats_service import (
    TerminalDashboardStatsService,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.preference_repository import (
    UserPreferenceCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.user_repository import (
    TerminalUserAdminCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.models.user import TerminalUserModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAdminDashboardOutSchema,
    TerminalUserAdminOutSchema,
    TerminalUserAdminUpdateSchema,
    TerminalUserDetailBasicInfoSchema,
    TerminalUserDetailBreathUsageSchema,
    TerminalUserDetailFocusUsageSchema,
    TerminalUserDetailFunctionUsageSchema,
    TerminalUserDetailHomepagePreferenceSchema,
    TerminalUserDetailNapUsageSchema,
    TerminalUserDetailOutSchema,
    TerminalUserDetailSleepUsageSchema,
    TerminalUserQueryParam,
    TerminalUserStatusActionOutSchema,
)
from app.core.base_schema import BatchSetAvailable
from app.core.exceptions import CustomException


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
        if status == "2":
            return "已注销"
        return "停用" if status == "1" else "启用"

    @staticmethod
    def _online_state(*, status: str | None, online: bool) -> int:
        if status == "2":
            return 2
        return 1 if online else 0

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
            row["is_online"] = cls._online_state(
                status=obj.status, online=online_map.get(obj.id, False)
            )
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
        login_meta = (await fetch_latest_login_meta_by_user_ids(auth.db, [user.id])).get(
            user.id, {}
        )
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
            is_online=cls._online_state(status=user.status, online=online),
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
            search_dict["status"] = ("!=", "2")
            search_dict["id"] = ("in", online_ids)
        elif online_raw == "0":
            online_ids = await snapshot_online_terminal_user_ids(redis)
            search_dict["status"] = ("!=", "2")
            if online_ids:
                search_dict["id"] = ("not in", online_ids)
        elif online_raw == "2":
            search_dict["status"] = ("eq", "2")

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
    async def get_terminal_user_dashboard_service(cls, *, auth: AuthSchema, id: int) -> dict:
        user = await TerminalUserAdminCRUD(auth).get_by_id_crud(id=id)
        if not user:
            raise CustomException(msg="终端用户不存在")
        dashboard = await TerminalDashboardStatsService.build_admin_dashboard_for_user(
            db=auth.db, user=user
        )
        return TerminalAdminDashboardOutSchema.model_validate(dashboard).model_dump(mode="json")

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

    @classmethod
    async def ban_terminal_user_service(cls, *, auth: AuthSchema, id: int) -> dict:
        user = await TerminalUserAdminCRUD(auth).get_by_id_crud(id=id)
        if not user:
            raise CustomException(msg="终端用户不存在")
        if user.status == "2":
            raise CustomException(msg="已注销用户不支持封禁/解封")
        from_status = user.status or "0"
        await TerminalUserAdminCRUD(auth).set_available_crud(ids=[id], status="1")
        return TerminalUserStatusActionOutSchema(
            user_id=id,
            from_status=from_status,
            to_status="1",
            effective_at=datetime.now(),
            operator_id=auth.user.id,
        ).model_dump(mode="json")

    @classmethod
    async def unban_terminal_user_service(cls, *, auth: AuthSchema, id: int) -> dict:
        user = await TerminalUserAdminCRUD(auth).get_by_id_crud(id=id)
        if not user:
            raise CustomException(msg="终端用户不存在")
        if user.status == "2":
            raise CustomException(msg="已注销用户不支持封禁/解封")
        from_status = user.status or "0"
        await TerminalUserAdminCRUD(auth).set_available_crud(ids=[id], status="0")
        return TerminalUserStatusActionOutSchema(
            user_id=id,
            from_status=from_status,
            to_status="0",
            effective_at=datetime.now(),
            operator_id=auth.user.id,
        ).model_dump(mode="json")
