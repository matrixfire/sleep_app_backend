from app.api.v1.module_common.identity.schemas import IdentityAssertion
from app.core.exceptions import CustomException


class AppleIdentityProvider:
    async def resolve(self, **kwargs: object) -> IdentityAssertion:
        raise CustomException(msg="apple 身份解析尚未实现")
