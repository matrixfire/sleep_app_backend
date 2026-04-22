from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.models.user_identity import (
    TerminalUserIdentityModel,
)
from app.core.base_crud import CRUDBase


class TerminalUserIdentityCRUD(CRUDBase[TerminalUserIdentityModel, dict, dict]):
    """终端用户身份映射 CRUD。"""

    def __init__(self, auth: AuthSchema) -> None:
        super().__init__(model=TerminalUserIdentityModel, auth=auth)

    async def get_by_provider_uid(
        self, *, provider: str, provider_uid: str
    ) -> TerminalUserIdentityModel | None:
        return await self.get(provider=provider, provider_uid=provider_uid, preload=[])
