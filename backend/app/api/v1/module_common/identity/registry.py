from app.api.v1.module_common.identity.schemas import IdentityAssertion
from app.core.exceptions import CustomException

_providers: dict[str, object] = {}


def get_identity_provider(provider: str):
    p = _providers.get(provider)
    if not p:
        # Lazy import providers to avoid pulling optional SDK deps (e.g. SMS)
        # when non-SMS flows are bootstrapped (logout/cancel/profile/admin queries).
        if provider == "wechat_mini":
            from app.api.v1.module_common.identity.providers.wechat_mini_provider import (
                WechatMiniIdentityProvider,
            )

            p = WechatMiniIdentityProvider()
        elif provider == "sms":
            from app.api.v1.module_common.identity.providers.sms_provider import (
                SmsIdentityProvider,
            )

            p = SmsIdentityProvider()
        else:
            raise CustomException(msg=f"不支持的身份渠道: {provider}")
        _providers[provider] = p
    if not p:
        raise CustomException(msg=f"不支持的身份渠道: {provider}")
    return p


async def resolve_identity(provider: str, **kwargs: object) -> IdentityAssertion:
    handler = get_identity_provider(provider)
    return await handler.resolve(**kwargs)
