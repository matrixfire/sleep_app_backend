import json
import uuid
from datetime import datetime, timedelta

from fastapi import Request
from redis.asyncio.client import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_system.auth.schema import (
    AuthSchema,
    JWTOutSchema,
    JWTPayloadSchema,
    LogoutPayloadSchema,
    RefreshTokenPayloadSchema,
)
from app.api.v1.module_ym_app_admin.user_manage.domain.behavior_event import (
    BEHAVIOR_LOGIN,
    TerminalBehaviorLogEventService,
)
from app.api.v1.module_common.identity.registry import resolve_identity
from app.api.v1.module_ym_app_admin.user_manage.domain.terminal_presence import (
    register_terminal_session,
    unregister_terminal_session,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.user_repository import (
    TerminalUserCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.identity_repository import (
    TerminalUserIdentityCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.models.user import TerminalUserModel
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalUserCreateSchema,
)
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
        identity = await resolve_identity("wechat_mini", js_code=js_code)
        openid = identity.provider_uid
        unionid = identity.union_id

        auth = TerminalAuthSchema(db=db, user=None, check_data_scope=False)
        user = await TerminalUserCRUD(auth).get(openid=openid)
        if not user:
            user = await TerminalUserCRUD(auth).create(
                data=TerminalUserCreateSchema(openid=openid, unionid=unionid)
            )
        else:
            if unionid and user.unionid != unionid:
                user = await TerminalUserCRUD(auth).update(id=user.id, data={"unionid": unionid})

        await cls._upsert_identity(
            db=db,
            user_id=user.id,
            provider="wechat_mini",
            provider_uid=openid,
            union_id=unionid,
        )

        token = await cls.finalize_login_service(
            request=request,
            db=db,
            redis=redis,
            user=user,
            login_type="miniapp",
        )
        log.info("终端用户登录成功 terminal_user_id=%s openid=%s", user.id, openid)
        return token

    @classmethod
    async def _upsert_identity(
        cls,
        *,
        db: AsyncSession,
        user_id: int,
        provider: str,
        provider_uid: str,
        union_id: str | None,
    ) -> None:
        """兼容期双写：维护 terminal_user_identity 映射。"""
        write_auth = AuthSchema(db=db, user=None, check_data_scope=False)
        crud = TerminalUserIdentityCRUD(write_auth)
        row = await crud.get_by_provider_uid(provider=provider, provider_uid=provider_uid)
        payload = {
            "user_id": user_id,
            "provider": provider,
            "provider_uid": provider_uid,
            "union_id": union_id,
        }
        if not row:
            await crud.create(payload)
            return
        patch_data = {}
        if row.user_id != user_id:
            patch_data["user_id"] = user_id
        if union_id and row.union_id != union_id:
            patch_data["union_id"] = union_id
        if patch_data:
            await crud.update(id=row.id, data=patch_data)

    @classmethod
    async def _touch_last_login(cls, db: AsyncSession, user_id: int) -> None:
        auth = TerminalAuthSchema(db=db, user=None, check_data_scope=False)
        await TerminalUserCRUD(auth).update(
            id=user_id, data={"last_login": datetime.now()}
        )

    @classmethod
    async def finalize_login_service(
        cls,
        *,
        request: Request,
        db: AsyncSession,
        redis: Redis,
        user: TerminalUserModel,
        login_type: str,
    ) -> JWTOutSchema:
        if user.status == "1":
            raise CustomException(msg="账号已被停用")
        if user.status == "2":
            raise CustomException(msg="账号已注销")

        session_id = str(uuid.uuid4())
        request.scope["terminal_session_id"] = session_id
        await cls._touch_last_login(db, user.id)

        auth = TerminalAuthSchema(db=db, user=None, check_data_scope=False)
        try:
            await TerminalBehaviorLogEventService.set_behavior_log(
                auth=auth,
                behavior_type=BEHAVIOR_LOGIN,
                specific_user=user,
                resource_dict={
                    "session_id": session_id,
                    "login_type": login_type,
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

        return JWTOutSchema(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type=settings.TOKEN_TYPE,
            expires_in=int(access_expires.total_seconds()),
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
        if user.status == "2":
            raise CustomException(msg="账号已注销")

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

    @classmethod
    async def _clear_all_terminal_sessions(cls, *, redis: Redis, terminal_user_id: int) -> None:
        """清理指定终端用户的全部 Redis 会话。"""
        session_set_key = f"terminal_uid_sessions:{terminal_user_id}"
        session_ids_raw = await redis.smembers(session_set_key)
        redis_keys: list[str] = []
        for raw in session_ids_raw:
            sid = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)
            if not sid:
                continue
            redis_keys.append(f"{RedisInitKeyConfig.TERMINAL_ACCESS_TOKEN.key}:{sid}")
            redis_keys.append(f"{RedisInitKeyConfig.TERMINAL_REFRESH_TOKEN.key}:{sid}")
        if redis_keys:
            await RedisCURD(redis).delete(*redis_keys)
        await RedisCURD(redis).delete(session_set_key)
        await redis.srem("terminal_online_user_ids", str(terminal_user_id))

    @classmethod
    async def cancel_account_service(
        cls,
        *,
        db: AsyncSession,
        redis: Redis,
        token: str,
        terminal_user_id: int,
    ) -> bool:
        """终端用户注销（v0.1）：逻辑注销并失效全部会话。"""
        payload = decode_access_token(token=token)
        session_info = json.loads(payload.sub)
        if session_info.get("user_type") != USER_TYPE_TERMINAL:
            raise CustomException(msg="请使用终端用户令牌注销")

        token_uid = session_info.get("terminal_user_id")
        if not token_uid or int(token_uid) != int(terminal_user_id):
            raise CustomException(msg="注销请求与当前登录用户不一致")

        auth = TerminalAuthSchema(db=db, user=None, check_data_scope=False)
        user = await TerminalUserCRUD(auth).get(id=terminal_user_id)
        if not user:
            raise CustomException(msg="用户不存在")
        if user.status == "2":
            raise CustomException(msg="账号已注销")

        await TerminalUserCRUD(auth).update(id=terminal_user_id, data={"status": "2"})
        await cls._clear_all_terminal_sessions(redis=redis, terminal_user_id=terminal_user_id)
        log.info("终端用户注销成功 terminal_user_id=%s", terminal_user_id)
        return True
