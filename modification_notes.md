**[2026-04-21 中午]**
* Goal: 对齐「平台用户管理」原型：终端运营端列表/详情返回 member_account、register_source、os_info、is_online；在线筛选；注册来源落库；占位重置密码接口。
* Files Touched: `backend/app/alembic/versions/20260421120000_add_terminal_user_register_source.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/model.py`, `schema.py`, `service.py`, `controller.py`, `terminal_presence.py`, `login_log_query.py`, `backend/app/core/base_crud.py`
* Action:
  * Alembic：为 `terminal_user` 增加可空列 `register_source`。
  * 微信首登创建用户时写入 `register_source=miniprogram`；登录后在 Redis 登记会话供 `is_online` 与 `online_status` 筛选。
  * 列表/详情批量补充最近登录 `os_info`（`user_login_log` 按用户 max(id)）；响应扩展 `TerminalUserAdminOutSchema` 字段。
  * `base_crud` 支持 `not in` 条件；新增 `POST /terminal/admin/user/{id}/password/reset` 返回 HTTP 501 说明。
