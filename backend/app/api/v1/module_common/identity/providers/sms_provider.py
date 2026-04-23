from app.api.v1.module_common.identity.schemas import IdentityAssertion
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
            # 占位短信发送逻辑：暂不接第三方平台，先打印审计日志。
            log.info(
                "短信验证码发送（占位） phone={} scene={} code={}",
                phone,
                scene,
                code,
            )

        return IdentityAssertion(provider="sms", provider_uid=phone, union_id=None)
