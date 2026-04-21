# module_ym_app_admin Routing Boundary Rules

This module contains both terminal-side APIs and operations-side APIs. To avoid auth dependency misuse, follow these rules.

## File Placement

- Terminal client endpoints must be implemented in `user_manage/terminal/client_controller.py`.
- Operations/admin endpoints must be implemented in `user_manage/terminal/admin_controller.py`.
- `user_manage/terminal/controller.py` is a compatibility export layer only.

## Auth Dependency Rules

- Client endpoints must use `Depends(get_current_terminal_user)` when auth is required.
- Client endpoints must not use `AuthPermission(...)`.
- Admin endpoints must use `AuthPermission(...)`.
- Admin endpoints must not use `get_current_terminal_user`.

## Router Rules

- Keep existing URL prefixes stable unless there is an explicit migration plan.
- Register routers in `user_manage/terminal/__init__.py` only.
- New platform-setting terminal APIs should be exported by `platform_settings/__init__.py` before being included by `terminal/__init__.py`.

## Review Checklist

- Does a new endpoint live in the correct controller file?
- Does it use the expected auth dependency for that boundary?
- Is there any new deep cross-folder import that can be replaced with package-level exports?
