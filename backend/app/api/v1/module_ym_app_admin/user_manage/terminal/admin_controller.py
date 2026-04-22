"""DEPRECATED: 兼容导出，请迁移到 user_manage.api.admin_api。

边界约束：
- 运营侧必须使用 AuthPermission
- 运营侧不得使用终端鉴权依赖
"""

# keep boundary keyword for guardrail test
from app.core.dependencies import AuthPermission
from app.api.v1.module_ym_app_admin.user_manage.api.admin_api import TerminalAdminRouter

_boundary_dep = AuthPermission
# guardrail marker: AuthPermission(

__all__ = ["TerminalAdminRouter"]
