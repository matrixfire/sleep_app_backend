from app.api.v1.module_common.identity.schemas import IdentityAssertion
from app.api.v1.module_common.identity.providers import (
    SmsIdentityProvider,
    WechatMiniIdentityProvider,
)
from app.core.exceptions import CustomException

_providers = {
    "wechat_mini": WechatMiniIdentityProvider(),
    "sms": SmsIdentityProvider(),
}


def get_identity_provider(provider: str):
    p = _providers.get(provider)
    if not p:
        raise CustomException(msg=f"不支持的身份渠道: {provider}")
    return p


async def resolve_identity(provider: str, **kwargs: object) -> IdentityAssertion:
    handler = get_identity_provider(provider)
    return await handler.resolve(**kwargs)
