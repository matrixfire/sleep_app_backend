from app.api.v1.module_common.identity.schemas import IdentityAssertion
from app.api.v1.module_common.wechat_core.mini_program_api import exchange_code_for_openid


class WechatMiniIdentityProvider:
    """微信小程序身份解析。"""

    async def resolve(self, **kwargs: object) -> IdentityAssertion:
        js_code = kwargs.get("js_code")
        if not isinstance(js_code, str) or not js_code:
            raise ValueError("js_code is required for wechat_mini provider")
        openid, session_key, unionid = await exchange_code_for_openid(js_code)
        return IdentityAssertion(
            provider="wechat_mini",
            provider_uid=openid,
            union_id=unionid,
            session_key=session_key,
        )
