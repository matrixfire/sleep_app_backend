**[2026-04-21 中午]**
* Goal: 对齐「平台用户管理」原型：终端运营端列表/详情返回 member_account、register_source、os_info、is_online；在线筛选；注册来源落库；占位重置密码接口。
* Files Touched: `backend/app/alembic/versions/20260421120000_add_terminal_user_register_source.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/model.py`, `schema.py`, `service.py`, `controller.py`, `terminal_presence.py`, `login_log_query.py`, `backend/app/core/base_crud.py`
* Action:
  * Alembic：为 `terminal_user` 增加可空列 `register_source`。
  * 微信首登创建用户时写入 `register_source=miniprogram`；登录后在 Redis 登记会话供 `is_online` 与 `online_status` 筛选。
  * 列表/详情批量补充最近登录 `os_info`（`user_login_log` 按用户 max(id)）；响应扩展 `TerminalUserAdminOutSchema` 字段。
  * `base_crud` 支持 `not in` 条件；新增 `POST /terminal/admin/user/{id}/password/reset` 返回 HTTP 501 说明。

**[2026-04-21 15:29:51]**
* Goal: 实现用户详情原型聚合接口，返回基础信息、主页偏好与功能使用设置，并修复详情链路相关结构问题。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/controller.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/crud.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/login_log_query.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 修复 `user/update/{id}` 与 `user/{id}/password/reset` 的控制器结构，恢复更新接口正常返回。
  * 新增详情聚合 schema（`basic_info`/`homepage_preference`/`function_usage`）并将详情接口响应切换到新模型。
  * 新增 `UserPreferenceCRUD`，在详情服务中聚合 `terminal_user + user_preference + user_login_log + Redis 在线态`。
  * 增加详情聚合测试用例，`tests/test_terminal.py` 全部 14 项通过。

**[2026-04-21 16:04:01]**
* Goal: 补齐终端四类行为日志触发写入（收藏/播放/浏览/分享），并提供触发接口与回归测试。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/log_event_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/controller.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/__init__.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 扩展统一行为写入服务，新增 `favorite/play/browse/share` 四类行为常量、字段白名单、必填校验与对应入库分支。
  * 新增四类触发入参 schema 与 `TerminalUserLogTriggerService`，按终端登录态写入行为日志。
  * 新增四个终端触发接口：`/terminal/behavior/favorite|play|browse|share` 并接入鉴权。
  * 补充 5 条测试（4 条触发+查询，1 条收藏 action 非法校验），`tests/test_terminal.py` 共 19 项通过。

**[2026-04-21 16:38:00]**
* Goal: 完成 `daily_recommend` 终端读取接口，实现数据库优先、无数据时 dummy 回退，并接入终端鉴权路由链路。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/platform_settings/daily_recommend/schema.py`, `backend/app/api/v1/module_ym_app_admin/platform_settings/daily_recommend/service.py`, `backend/app/api/v1/module_ym_app_admin/platform_settings/daily_recommend/controller.py`, `backend/app/api/v1/module_ym_app_admin/platform_settings/daily_recommend/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/__init__.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 `GET /terminal/daily-recommend/today` 终端接口，使用 `get_current_terminal_user` + `db_getter`，返回统一 `ResponseSchema`。
  * 在 service 中实现生效日期与状态筛选、随机挑选库内记录；无记录时从内置 dummy 名言池随机回退并标记 `is_dummy=true`。
  * 将 `daily_recommend` 子路由接入 `terminal_router`，确保随现有终端路由注册链路加载。
  * 新增 3 条测试覆盖：未鉴权 401、已鉴权 200 返回字段、fallback 逻辑返回 dummy；`tests/test_terminal.py` 共 22 项通过。

**[2026-04-21 17:05:00]**
* Goal: 按最小改动原则完成 `module_ym_app_admin` 边界拆分，隔离终端与运营路由实现并增加防串用护栏。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/client_controller.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/admin_controller.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/controller.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/__init__.py`, `backend/app/api/v1/module_ym_app_admin/platform_settings/__init__.py`, `backend/app/api/v1/module_ym_app_admin/__init__.py`, `backend/app/api/v1/module_ym_app_admin/ROUTING_BOUNDARY.md`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 将原 `terminal/controller.py` 的终端侧与运营侧接口实现拆分到 `client_controller.py` 和 `admin_controller.py`，保留原路径与鉴权语义不变。
  * 将 `terminal/controller.py` 精简为兼容导出层，并调整 `terminal/__init__.py` 从新控制器文件聚合路由。
  * 新增 `platform_settings` 与 `module_ym_app_admin` 聚合导出，减少深层 import 耦合。
  * 新增 `ROUTING_BOUNDARY.md` 与结构约束测试，防止未来再次混用 `get_current_terminal_user` 与 `AuthPermission`；`tests/test_terminal.py` 共 23 项通过。

**[2026-04-21 17:28:00]**
* Goal: 实现终端首页统计看板接口，为个人页面提供用户头部信息与睡眠/冥想/专注三类聚合统计数据。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/client_controller.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 在 `schema.py` 新增 dashboard 响应模型（`header/sleep/meditation/focus`），明确分钟数、质量分与平均次数字段语义。
  * 在 `service.py` 新增 `get_dashboard_service`，按终端用户聚合 `user_sleep_record/user_meditation_record/user_focus_record` 计算总时长、平均时长、平均次数与相遇天数。
  * 在 `client_controller.py` 新增 `GET /terminal/profile/dashboard`（终端鉴权）并接入统一响应包装。
  * 在 `test_terminal.py` 补充 dashboard 未鉴权与登录态结构断言，`tests/test_terminal.py` 共 24 项通过。
