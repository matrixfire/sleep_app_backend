import random
import re

from fastapi import Request
from redis.asyncio.client import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_common.identity.registry import resolve_identity
from app.api.v1.module_system.auth.schema import AuthSchema, JWTOutSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.identity_repository import (
    TerminalUserIdentityCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.repositories.user_repository import (
    TerminalUserCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.services.auth_service import TerminalLoginService
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    PhoneCodeSendOutSchema,
    TerminalAuthSchema,
    TerminalUserCreateSchema,
)
from app.common.enums import RedisInitKeyConfig
from app.core.exceptions import CustomException
from app.core.redis_crud import RedisCURD

PHONE_PATTERN = re.compile(r"^1\d{10}$")
SMS_CODE_PATTERN = re.compile(r"^\d{4}$")
SMS_CODE_TTL_SECONDS = 300
SMS_CODE_COOLDOWN_SECONDS = 60
SMS_MAX_FAIL_COUNT = 5


def _sms_code_key(phone: str, scene: str) -> str:
    return f"{RedisInitKeyConfig.TERMINAL_SMS_CODE.key}:{scene}:{phone}"


def _sms_fail_key(phone: str, scene: str) -> str:
    return f"{RedisInitKeyConfig.TERMINAL_SMS_CODE.key}:fail:{scene}:{phone}"


def _sms_cooldown_key(phone: str, scene: str) -> str:
    return f"{RedisInitKeyConfig.TERMINAL_SMS_CODE.key}:cooldown:{scene}:{phone}"


def _sms_openid(phone: str) -> str:
    return f"sms_{phone}"


class TerminalSmsAuthService:
    """APP 手机验证码登录。"""

    @classmethod
    def _validate_phone(cls, phone: str) -> None:
        if not PHONE_PATTERN.match(phone):
            raise CustomException(msg="手机号格式不正确")

    @classmethod
    def _validate_code(cls, code: str) -> None:
        if not SMS_CODE_PATTERN.match(code):
            raise CustomException(msg="验证码格式不正确", status_code=400)

    @classmethod
    async def send_code_service(
        cls,
        *,
        redis: Redis,
        phone: str,
        scene: str,
    ) -> PhoneCodeSendOutSchema:
        cls._validate_phone(phone)
        sms_scene = scene or "app_login"
        redis_curd = RedisCURD(redis)
        cooldown_key = _sms_cooldown_key(phone, sms_scene)
        if await redis_curd.exists(cooldown_key):
            ttl = await redis_curd.ttl(cooldown_key)
            raise CustomException(
                msg=f"发送过于频繁，请{max(ttl, 1)}秒后重试",
                status_code=400,
            )

        code = f"{random.randint(0, 9999):04d}"
        code_key = _sms_code_key(phone, sms_scene)
        await redis_curd.set(code_key, code, expire=SMS_CODE_TTL_SECONDS)
        await redis_curd.set(
            cooldown_key,
            "1",
            expire=SMS_CODE_COOLDOWN_SECONDS,
        )
        await redis_curd.delete(_sms_fail_key(phone, sms_scene))

        await resolve_identity(
            "sms",
            action="send_code",
            phone=phone,
            code=code,
            scene=sms_scene,
        )
        return PhoneCodeSendOutSchema(
            cooldown_seconds=SMS_CODE_COOLDOWN_SECONDS,
            expire_seconds=SMS_CODE_TTL_SECONDS,
        )

    @classmethod
    async def phone_login_service(
        cls,
        *,
        request: Request,
        db: AsyncSession,
        redis: Redis,
        phone: str,
        code: str,
        scene: str,
    ) -> JWTOutSchema:
        cls._validate_phone(phone)
        cls._validate_code(code)
        sms_scene = scene or "app_login"
        redis_curd = RedisCURD(redis)
        code_key = _sms_code_key(phone, sms_scene)
        fail_key = _sms_fail_key(phone, sms_scene)

        current_fail_count = await redis_curd.get(fail_key)
        if current_fail_count:
            fail_count = int(current_fail_count)
            if fail_count >= SMS_MAX_FAIL_COUNT:
                raise CustomException(msg="验证码错误次数过多，请重新获取", status_code=400)

        cached_code = await redis_curd.get(code_key)
        if cached_code is None:
            raise CustomException(msg="验证码已过期，请重新获取", status_code=400)

        cached_code_text = (
            cached_code.decode("utf-8")
            if isinstance(cached_code, (bytes, bytearray))
            else str(cached_code)
        )
        if cached_code_text != code:
            fail_count = await redis.incr(fail_key)
            ttl = await redis.ttl(code_key)
            if ttl > 0:
                await redis.expire(fail_key, ttl)
            remain = max(SMS_MAX_FAIL_COUNT - int(fail_count), 0)
            raise CustomException(msg=f"验证码错误，还可重试{remain}次", status_code=400)

        await redis_curd.delete(code_key, fail_key)
        identity = await resolve_identity(
            "sms",
            action="resolve",
            phone=phone,
            scene=sms_scene,
        )

        auth = TerminalAuthSchema(db=db, user=None, check_data_scope=False)
        identity_auth = AuthSchema(db=db, user=None, check_data_scope=False)
        user_crud = TerminalUserCRUD(auth)
        identity_crud = TerminalUserIdentityCRUD(identity_auth)
        identity_row = await identity_crud.get_by_provider_uid(
            provider="sms",
            provider_uid=identity.provider_uid,
        )
        user = None
        if identity_row:
            user = await user_crud.get(id=identity_row.user_id)

        if not user:
            user = await user_crud.get(phone=phone)

        if not user:
            user = await user_crud.create(
                data=TerminalUserCreateSchema(
                    openid=_sms_openid(phone),
                    unionid=None,
                    register_source="app",
                )
            )
            user = await user_crud.update(id=user.id, data={"phone": phone})
        elif user.phone != phone:
            user = await user_crud.update(id=user.id, data={"phone": phone})

        await TerminalLoginService._upsert_identity(
            db=db,
            user_id=user.id,
            provider="sms",
            provider_uid=identity.provider_uid,
            union_id=identity.union_id,
        )

        return await TerminalLoginService.finalize_login_service(
            request=request,
            db=db,
            redis=redis,
            user=user,
            login_type="sms",
        )
