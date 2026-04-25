from app.api.v1.module_common.identity.schemas import IdentityAssertion
from app.config.setting import settings
from app.core.exceptions import CustomException
from app.core.logger import log


class SmsIdentityProvider:
    async def resolve(self, **kwargs: object) -> IdentityAssertion:
        action = kwargs.get("action")
        phone = kwargs.get("phone")
        if not isinstance(phone, str) or not phone:
            raise CustomException(msg="sms provider 缺少手机号")

        if action == "send_code":
            code = kwargs.get("code")
            scene = kwargs.get("scene") or "app_login"
            if not isinstance(code, str) or not code:
                raise CustomException(msg="sms provider 缺少验证码")
            try:
                from app.api.v1.module_common.sms_core import (
                    TencentSMSService,
                    load_tencent_sms_config,
                )
            except ModuleNotFoundError as exc:
                log.warning("短信 SDK 不可用，自动降级为日志发送 phone={} err={}", phone, exc)
                return IdentityAssertion(provider="sms", provider_uid=phone, union_id=None)

            config = load_tencent_sms_config()
            if settings.TENCENTSMS_ENABLE and config.is_ready:
                try:
                    sms_service = TencentSMSService(config=config)
                    response = sms_service.send_verification_code(
                        phone_number=phone,
                        code=code,
                        session_context=str(scene),
                    )
                    log.info("短信验证码发送成功 phone={} scene={} response={}", phone, scene, response)
                except Exception as exc:
                    log.error("短信验证码发送失败 phone={} scene={} err={}", phone, scene, exc)
                    raise CustomException(msg="短信验证码发送失败，请稍后重试") from exc
            else:
                # 非生产默认走降级日志，避免无配置时阻断本地联调。
                log.info(
                    "短信验证码发送（降级） phone={} scene={} code={} enable={} ready={}",
                    phone,
                    scene,
                    code,
                    settings.TENCENTSMS_ENABLE,
                    config.is_ready,
                )

        return IdentityAssertion(provider="sms", provider_uid=phone, union_id=None)
