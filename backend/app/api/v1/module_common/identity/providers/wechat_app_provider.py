from app.api.v1.module_common.identity.schemas import IdentityAssertion
from app.core.exceptions import CustomException


class WechatAppIdentityProvider:
    async def resolve(self, **kwargs: object) -> IdentityAssertion:
        raise CustomException(msg="wechat_app 身份解析尚未实现")
