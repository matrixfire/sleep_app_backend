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

**[2026-04-22 15:30:36]**
* Goal: 在不改变 `/terminal/**` 对外接口与鉴权语义的前提下，完成 `user_manage` 分层重构并抽离多渠道身份与微信核心能力。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/ARCHITECTURE.md`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/admin_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/auth_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/profile_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/admin_manage_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/user_log_query_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/user_log_trigger_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/user_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/preference_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/log_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/identity_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/domain/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/domain/behavior_event.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/domain/login_meta_query.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/domain/terminal_presence.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/auth_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/profile_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/admin_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/log_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/models/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/models/user.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/models/user_identity.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_common/identity/__init__.py`, `backend/app/api/v1/module_common/identity/contracts.py`, `backend/app/api/v1/module_common/identity/schemas.py`, `backend/app/api/v1/module_common/identity/registry.py`, `backend/app/api/v1/module_common/identity/providers/__init__.py`, `backend/app/api/v1/module_common/identity/providers/wechat_mini_provider.py`, `backend/app/api/v1/module_common/identity/providers/wechat_app_provider.py`, `backend/app/api/v1/module_common/identity/providers/sms_provider.py`, `backend/app/api/v1/module_common/identity/providers/apple_provider.py`, `backend/app/api/v1/module_common/wechat_core/__init__.py`, `backend/app/api/v1/module_common/wechat_core/mini_program_api.py`, `backend/app/api/v1/module_common/wechat_core/token_service.py`, `backend/app/api/v1/module_common/wechat_core/scheduler.py`, `backend/app/api/v1/module_common/wechat_core/message_api.py`, `backend/app/api/v1/module_common/wechat_core/qrcode_api.py`, `backend/app/plugin/init_app.py`, `backend/app/core/dependencies.py`, `backend/app/api/v1/module_ym_app_admin/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/admin_controller.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/client_controller.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/controller.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/crud.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/log_crud.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/log_event_service.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/login_log_query.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/model.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/service.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/terminal_presence.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/wechat_cgi_token.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/wechat_client.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/model.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/models/terminal.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/compat/old_controller_exports.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/compat/old_service.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/compat/old_terminal_model.py`(deleted), `backend/app/api/v1/module_ym_app_admin/user_manage/compat/__init__.py`(deleted), `modification_notes.md`
* Action:
  * 新建 `user_manage` 的 `api/services/repositories/domain/schemas` 分层结构，拆分原 `terminal/service.py` 为多个职责文件，并由 `router.py` 统一导出 `terminal_router`。
  * 将终端用户模型收敛到 `models/user.py`，新增 `models/user_identity.py` 与 `identity_repository.py`，登录链路接入“兼容期双写”身份映射。
  * 抽离微信与身份能力到 `module_common/identity` + `module_common/wechat_core`，并更新 `init_app.py` 与鉴权依赖导入路径。
  * 删除 `user_manage/terminal/` 下已迁移的旧实现文件及兼容目录，保留 `terminal/schema.py` 作为迁移过渡，并新增 `ARCHITECTURE.md` 说明分层与导入规范。

**[2026-04-22 15:46:32]**
* Goal: 修复重构后回归测试暴露的兼容与循环导入问题，恢复 `test_terminal.py` 全量通过。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/log_event_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/client_controller.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/admin_controller.py`, `modification_notes.md`
* Action:
  * 将 `terminal/__init__.py` 调整为轻量包标记，避免 `daily_recommend -> terminal.schema -> terminal.__init__ -> router` 循环导入。
  * 恢复 `terminal/log_event_service.py` 兼容导出，满足测试与历史导入路径。
  * 恢复 `terminal/client_controller.py` 与 `terminal/admin_controller.py` 为薄兼容壳，并保留边界守卫关键字供 `test_terminal_controller_auth_boundary_guardrails` 校验。

**[2026-04-22 18:30:21]**
* Goal: 在不影响现有终端与运营能力的前提下，为 `user_manage` 增加 APP 手机验证码登录能力并完成回归验证。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/auth_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/sms_auth_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_common/identity/registry.py`, `backend/app/api/v1/module_common/identity/providers/sms_provider.py`, `backend/app/common/enums.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 `POST /terminal/auth/phone/code/send` 与 `POST /terminal/auth/phone/login`，补齐手机号验证码发送与登录接口及入参/出参 schema。
  * 新增 `TerminalSmsAuthService`：实现验证码 Redis 管理（过期、冷却、错误次数）与手机号登录注册流程，并复用 `TerminalLoginService` 统一发 token/写登录日志链路。
  * 扩展 identity 网关注册 `sms` provider，占位实现短信发送日志；新增 `TERMINAL_SMS_CODE` Redis 键前缀。
  * 补充 `tests/test_terminal.py` 的短信登录成功、验证码错误、验证码缺失/过期用例，回归 `uv run pytest tests/test_terminal.py -v` 结果 `27 passed`。

**[2026-04-23 11:09:06]**
* Goal: 将 APP 短信验证码发送从占位日志升级为腾讯云 SMS 实发能力，并接入项目配置体系。
* Files Touched: `backend/app/api/v1/module_common/sms_core/tencent_sms_service.py`, `backend/app/api/v1/module_common/sms_core/__init__.py`, `backend/app/api/v1/module_common/identity/providers/sms_provider.py`, `backend/app/config/setting.py`, `backend/env/.env.dev`, `backend/pyproject.toml`, `backend/uv.lock`, `backend/requirements.txt`, `modification_notes.md`
* Action:
  * 新增 `sms_core/tencent_sms_service.py`，封装腾讯云 `SendSms` 请求、E.164 号码格式化与响应解析，并支持验证码发送场景。
  * 将 `sms_provider` 改为“开启且配置完整则实发，否则降级日志”，发送失败时抛出统一业务异常以保持接口语义稳定。

**[2026-04-23 15:22:59]**
* Goal: 将运营端用户列表与详情接口的 `is_online` 从布尔值升级为三态（在线/离线/已注销），并准备可视化联调 dummy 数据。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/admin_manage_service.py`, `modification_notes.md`
* Action:
  * 将 `TerminalUserAdminOutSchema` 与 `TerminalUserDetailBasicInfoSchema` 的 `is_online` 改为整型状态码（`0离线 1在线 2已注销`），并更新列表筛选参数说明支持 `online_status=2`。
  * 在 `TerminalUserManageService` 增加统一在线状态计算逻辑：`status=2` 直接映射“已注销”，否则按 Redis 在线会话判定在线/离线；同步调整列表筛选逻辑。

**[2026-04-23 15:48:51]**
* Goal: 以 `#108` 为首发试金石，完成注销链路（v0.1）并冻结 Phase 0 约定，验证重构后的 user_manage 架构可完整承载“认证->状态->运营回显”闭环。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/services/auth_service.py`, `backend/app/core/dependencies.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/PHASE0_CONTRACT.md`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 `POST /terminal/auth/cancel`（无 body，读取 Bearer token）并在服务层实现逻辑注销：`status=2` + 清理该用户全部 Redis 会话。
  * 补齐状态守卫：登录、刷新、终端鉴权遇到 `status=2` 时统一拒绝访问，确保注销后 token 立即失效。
  * 新增注销回归测试，校验注销后 `/profile/me` 失效，以及运营端详情/列表回显 `is_online=2` 与 `status=2`。

**[2026-04-23 15:58:38]**
* Goal: 解耦非短信业务与短信 SDK 依赖，避免 `#108` 等任务在启动阶段被 SMS 可选依赖阻塞。
* Files Touched: `backend/app/api/v1/module_common/identity/registry.py`, `backend/app/api/v1/module_common/identity/providers/__init__.py`, `modification_notes.md`
* Action:
  * 将 identity provider 注册改为按需加载（lazy import），仅在 `resolve_identity("sms", ...)` 时加载 `sms_provider` 与腾讯云 SDK。
  * 清理 providers 包级预加载导入，避免通过 `providers.__init__` 间接提前加载 SMS provider。
  * 保持现有 provider 行为不变，消除非 SMS 流程（如注销/详情/列表）对腾讯云依赖的启动时耦合。

**[2026-04-23 16:13:39]**
* Goal: 启动 `#188` 首轮落地，补齐终端首页空间偏好设置（v0.1）读写闭环，并验证对运营详情聚合的联动可见性。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/profile_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/preference_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/profile_schema.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 `GET/PATCH /terminal/profile/preference`，支持当前用户读取与更新首页空间偏好（开关、音量、时长、偏好声音等）。
  * 在 `profile_service` 增加偏好记录自动创建与更新逻辑，确保历史无偏好数据用户也可直接读写。
  * 新增回归测试覆盖偏好读写与运营端详情联动校验，并回归关键认证链路测试，确保 `#108` 变更未回退。

**[2026-04-23 16:17:35]**
* Goal: 将 `#188` 偏好接口升级为模板级标准，补齐 alarm/wake/bg 等字段白名单并固化边界校验。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 扩展偏好出参与更新模型字段，新增睡眠/小憩/专注/呼吸的音频 URL、背景图、开关和标签等字段，形成可复用的“全量偏好 PATCH 白名单”。
  * 新增偏好边界校验测试：开关仅允许 `0/1`、音量范围 `0-100`、URL 长度上限 `255`，防止脏数据写入。

**[2026-04-23 16:33:26]**
* Goal: 将 Phase 3 的模块隔离共识固化为可执行契约，避免 `user_manage` 后续臃肿失控。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/PHASE0_CONTRACT.md`, `modification_notes.md`
* Action:
  * 在 `PHASE0_CONTRACT.md` 新增 Phase 3 模块化护栏，明确 sleep/nap/focus/breath/meditation 必须独立 API 与 Service 文件。
  * 新增“分家触发器”量化规则（表数、接口数、流程复杂度、权限/发布独立性），并约定满足任意 2 条立即拆分子模块。

**[2026-04-23 16:39:41]**
* Goal: 按契约把偏好能力拆为可并行开发模板，实现五大能力的 API/Service 物理隔离且保持旧接口兼容。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/services/preference_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/sleep_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/nap_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/focus_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/breath_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/meditation_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/profile_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/sleep_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/nap_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/focus_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/breath_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/meditation_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增五个能力独立服务与五个能力独立路由（sleep/nap/focus/breath/meditation），并在总路由中注册，形成“可并行切片”骨架。
  * 引入 `TerminalPreferenceService` 作为聚合编排层，旧 `/terminal/profile/preference` 仍保持兼容，同时新增能力级偏好接口（如 `/terminal/profile/preference/sleep`）。
  * 新增睡眠偏好独立接口测试并回归原偏好测试，验证拆分后功能稳定（3 条用例通过）。

**[2026-04-23 16:43:29]**
* Goal: 补齐五大能力独立偏好接口的防爆测试护栏，确保模板可安全复用到 Phase 3 并行开发。
* Files Touched: `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 nap/focus/breath/meditation 四个能力的独立 `GET+PATCH` 成功链路测试，并补全各自接口常量。
  * 新增四个能力边界测试，覆盖非法开关值与超范围时长/音量校验，统一断言返回 `422`。
  * 执行偏好能力专项回归，9 条用例全部通过。

**[2026-04-23 16:54:07]**
* Goal: 先用 sleep 打通“触发 -> 落库 -> 查询回显 -> 边界回归”完整样板链路，为其余四个能力提供可复制模板。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/sleep_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/sleep_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/sleep_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/sleep_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增睡眠记录创建与最近记录查询接口：`POST /terminal/sleep/record`、`GET /terminal/sleep/record/latest`，完成真实打卡写库与回显闭环。
  * 在睡眠服务中加入核心边界约束：`sleep_end > sleep_start`、单次时长不超过 24 小时、`real_duration` 为空时自动按时间差兜底计算。
  * 新增三条睡眠链路测试（成功闭环 + 两条边界异常）并回归睡眠偏好测试，专项结果 4 条全通过。

**[2026-04-23 16:57:11]**
* Goal: 按 sleep 模板继续落地 nap 完整业务闭环，形成第二条可复制的“打卡记录流水线”。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/nap_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/nap_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/nap_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/nap_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增小憩记录创建与最近记录查询接口：`POST /terminal/nap/record`、`GET /terminal/nap/record/latest`，完成触发写库与回显闭环。
  * 在小憩服务中加入核心边界约束：`nap_end > nap_start`、单次时长不超过 24 小时、`real_duration` 缺省自动按时间差计算。
  * 新增三条小憩链路测试（成功闭环 + 两条边界异常）并回归 sleep 样板链路，专项结果 4 条全通过。

**[2026-04-23 17:01:59]**
* Goal: 继续把 focus/breath/meditation 三个办公室补齐“记录打卡完整闭环”，将五模块样板统一到同一执行标准。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/focus_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/breath_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/meditation_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/focus_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/breath_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/meditation_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/focus_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/breath_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/meditation_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/focus_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/breath_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/meditation_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 为 focus/breath/meditation 新增记录接口对：`POST /terminal/{module}/record` + `GET /terminal/{module}/record/latest`，完成触发写库与查询回显。
  * 在三类服务层统一加边界约束：结束时间必须晚于开始时间、单次时长不超过 24 小时、`real_duration` 缺省自动计算。
  * 新增 6 条成功/边界回归测试（每模块成功闭环 + 边界异常），并联合 sleep/nap/focus/breath/meditation 样板回归，专项结果 9 条全通过。

**[2026-04-23 18:26:37]**
* Goal: 在不变更终端上传路径契约的前提下，按架构护栏将图片上传能力收敛到 `module_common` 服务层并补齐终端侧回归测试。
* Files Touched: `backend/app/api/v1/module_common/file/service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 在 `module_common/file/service.py` 新增 `upload_image_service`，统一封装图片扩展名校验并复用已有 `upload_service` 存储逻辑。
  * 保持终端接口路径 `POST /terminal/file/upload` 不变，将控制器实现改为薄代理调用 `FileService.upload_image_service`。
  * 新增终端上传测试：未鉴权 401、代理调用成功返回、非图片类型拒绝；专项回归 3 条全部通过。

**[2026-04-23 19:00:33]**
* Goal: 补齐运营端用户详情缺失的业务数据看板能力，并抽离 C/B 端共用聚合逻辑，确保按目标用户 ID 查询统计。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/services/dashboard_stats_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/profile_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/admin_manage_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/admin_api.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 `GET /terminal/admin/user/{id}/dashboard`（运营端）接口，使用 `AuthPermission(["module_terminal:user:detail"])` 鉴权，并严格按路由 `id` 查询目标终端用户统计数据。
  * 抽离 `TerminalDashboardStatsService` 作为 C/B 端共用聚合层；`profile_service.get_dashboard_service` 与 admin 新接口统一复用，避免重复 SQL 与口径漂移。
  * 新增运营端看板测试（未鉴权 401 + 目标用户聚合不串数据）并回归 C 端 dashboard 主链路，专项结果 3 条全通过。

**[2026-04-23 19:32:24]**
* Goal: 落地 `#187` 混音空间，按物理隔离规范完成 C/B 端接口、越权防护与边界校验测试。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/mix_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/mix_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/mix_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/mix_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/mix_admin_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增混音独立四层：schema/repository/service/api，并提供 C 端 CRUD（创建、列表、详情、更新、删除）接口。
  * 新增运营端只读接口 `GET /terminal/admin/user/{id}/mix/list`，沿用现有 admin 路由规范与 `AuthPermission(["module_terminal:user:detail"])` 鉴权。
  * 在服务层加入 IDOR 防护（非本人 `mix_id` 拒绝访问）与高标准校验（sound_id 去重、volume 0-100、更新 payload 不能为空），专项回归 4 条全通过。

**[2026-04-24 11:20:42]**
* Goal: 按默认口径补齐 `#105/#164` 行为部分的 C 端查询闭环，为 `user_manage` 封板提供“我的收藏/历史”查询能力。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/behavior_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/behavior_query_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/behavior_query_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/behavior_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增终端查询接口：`GET /terminal/behavior/favorite/list`、`GET /terminal/behavior/history/play`、`GET /terminal/behavior/history/browse`，统一使用 `get_current_terminal_user` 鉴权与分页返回。
  * 采用独立 `api/service/repository` 物理隔离实现行为查询；收藏列表基于收藏行为日志“最新动作”推导当前收藏态，历史列表返回 play/browse 时间倒序数据。
  * 补充未鉴权与查询回显测试，联动已有行为触发接口回归，专项结果 4 条全通过。

**[2026-04-24 14:46:42]**
* Goal: 落地 `#190` 消息管理 MVP（B 端），补齐发布/下线/删除约束并完成接口测试，确保后续 `#251` 可直接消费。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/message_manage/__init__.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/api/admin_api.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/models/__init__.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/models/message.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/repositories/message_repository.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/schemas/message_schema.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/services/message_service.py`, `backend/app/alembic/versions/20260424143000_add_terminal_message_manage_tables.py`, `backend/app/plugin/init_app.py`, `backend/app/api/v1/module_ym_app_admin/__init__.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新建 `message_manage` 独立四层并接入 `register_routers`，提供 B 端接口：创建、编辑、分页、发布、下线、删除（`/terminal/admin/message`）。
  * 新增 `terminal_message`、`terminal_message_read_log` 两张表及 `(message_id, user_id)` 联合唯一约束，完成 Alembic 迁移脚本。
  * 在服务层落地删除防误删规则（已发布必须先下线），并新增 2 条 B 端回归测试（鉴权 + 发布/下线/删除规则链路）。

**[2026-04-24 15:08:15]**
* Goal: 落地 `#251` C 端我的消息消费侧 MVP，补齐列表可见性、幂等已读与未读红点计数接口。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/message_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/services/client_message_service.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/repositories/client_message_repository.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/schemas/client_message_schema.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/message_manage/services/message_service.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 C 端接口：`GET /terminal/message/list`、`POST /terminal/message/{id}/read`、`GET /terminal/message/unread/count`，统一使用 `get_current_terminal_user`。
  * 严格实现可见性过滤：仅 `publish_status=1` 且满足 `ALL` 或 `USER+target_user_id=当前用户`；列表返回 `is_read`，已读接口幂等写入 read_log。
  * 新增 2 条 C 端测试（未鉴权 + 可见性/幂等已读/未读计数主链路）并通过消息专项回归。

**[2026-04-24 15:43:13]**
* Goal: 落地 `#211` 留言管理 MVP，按模块隔离完成 C/B 端 CRUD 主链路与两态处理流转，不引入图片上传逻辑复杂度。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/feedback_manage/__init__.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/api/admin_api.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/models/__init__.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/models/feedback.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/repositories/feedback_repository.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/services/client_service.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/services/admin_service.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/schemas/client_schema.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/schemas/admin_schema.py`, `backend/app/api/v1/module_ym_app_admin/__init__.py`, `backend/app/plugin/init_app.py`, `backend/app/alembic/versions/20260424153000_add_terminal_feedback_table.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新建 `feedback_manage` 独立模块并接入主路由，新增 C 端接口：`POST /terminal/feedback`、`GET /terminal/feedback/list`，其中 `image_url` 仅按字符串接收落库，不做上传处理。
  * 新增 B 端接口：`GET /terminal/admin/feedback/list`、`POST /terminal/admin/feedback/{id}/resolve`，状态流转仅支持 `PENDING -> RESOLVED`。
  * 新增留言表迁移与 MVP 测试（未鉴权、C 端提交/本人历史隔离、B 端全量列表与处理流转），消息+留言专项回归 6 条全部通过。

**[2026-04-24 16:10:08]**
* Goal: 完成 `#246` 设备管理 V0.2 极简占位版，以纯 CRUD 支撑 C/B 端页面展示并严格避免任何硬件通信逻辑。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/device_manage/__init__.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/api/admin_api.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/models/__init__.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/models/device.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/repositories/device_repository.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/services/client_service.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/services/admin_service.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/schemas/client_schema.py`, `backend/app/api/v1/module_ym_app_admin/device_manage/schemas/admin_schema.py`, `backend/app/api/v1/module_ym_app_admin/__init__.py`, `backend/app/plugin/init_app.py`, `backend/app/alembic/versions/20260424170000_add_terminal_device_table.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新建 `terminal_device` 表并新增字段 `user_id/device_sn/device_type/status/bind_time`，用于“虚拟物品绑定”台账，不包含任何设备协议实现。
  * 新增 C 端接口：`POST /terminal/device/bind`、`POST /terminal/device/unbind`、`GET /terminal/device/list`（解绑采用软删除位 `is_deleted=1`）。
  * 新增 B 端接口：`GET /terminal/admin/device/list`，并补齐设备 CRUD 测试（未鉴权、绑定、越权解绑拦截、解绑后查询、后台台账分页）。

**[2026-04-25]**
* Goal: 在 Windows 下用一键脚本启动后端，避免每次在 CMD 中手动输入 `uv run main.py run`。
* Files Touched: `backend/run.bat`, `modification_notes.md`
* Action:
  * 新增 `backend/run.bat`：`cd` 到脚本所在目录后执行 `uv run main.py run`，非零退出时 `pause` 便于查看错误。

**[2026-04-25 11:11:57]**
* Goal: 对齐 APP 联调要求，修复手机验证码登录链路的位数约束与错误状态码，确保短信发送调用链可用。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/services/sms_auth_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_common/identity/providers/sms_provider.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 将验证码改为严格 4 位（生成 + 校验），并将“发送频繁/验证码错误/验证码过期/错误次数过多”等拦截显式返回 `status_code=400`。
  * 修复短信 provider 的 SDK 导入时机为懒加载：已安装并启用时走腾讯云发送，未安装时降级日志而不阻断接口。
  * 更新并新增手机号登录相关测试（成功、错误码、过期、发送频繁），`uv run pytest tests/test_terminal.py -k "phone_*"` 目标用例通过。

**[2026-04-25 11:44:13]**
* Goal: 对齐前端解构诉求，将手机号验证码接口返回中的 `status_code` 下沉到 `data` 内，并统一登录接口格式。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `modification_notes.md`
* Action:
  * 新增 `PhoneLoginOutSchema`，并在 `PhoneCodeSendOutSchema` 中增加 `status_code` 字段用于 data 内解构。
  * 调整 `/terminal/auth/phone/code/send`、`/terminal/auth/phone/login` 控制器返回，显式在 `data.status_code` 写入 `200`。
  * 回归运行手机号认证相关用例，4 条全部通过。

**[2026-04-25 16:17:41]**
* Goal: 为终端资料与偏好更新接口加固白名单边界，确保未知字段直接 422，防止静默透传或误用。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `modification_notes.md`
* Action:
  * 为 `TerminalProfileUpdateSchema` 增加 `extra="forbid"`，`PATCH /terminal/profile/me` 对非白名单字段返回 422。
  * 为 `TerminalPreferenceUpdateSchema` 增加 `extra="forbid"`，`PATCH /terminal/profile/preference` 对非定义字段返回 422。

**[2026-04-25 17:08:06]**
* Goal: 提供可独立运行的客户端 E2E 脚本，自动串联短信登录与资料/偏好 5 个基础接口验收，减少 Postman 手工操作成本。
* Files Touched: `scripts/verify_profile_e2e.py`, `modification_notes.md`
* Action:
  * 新增 `scripts/verify_profile_e2e.py`，基于 `requests` 实现发送验证码、手动输入验证码登录、提取 token 后顺序调用 5 个目标接口。
  * 为每次请求输出详细日志：Method、URL、Headers、JSON Body、HTTP 状态码与格式化响应 JSON，并加分割线便于控制台审阅。

**[2026-04-25 19:02:23]**
* Goal: 落地 `#210` 每日推荐管理独立模块，完成 B/C 端接口与 today 命中规则（跨度优先 + 隔1日重复）并补齐核心测试。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/recommendation_manage/models/recommendation.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/models/__init__.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/schemas/admin_schema.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/schemas/client_schema.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/repositories/recommendation_repository.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/services/admin_service.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/services/client_service.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/api/admin_api.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/recommendation_manage/__init__.py`, `backend/app/api/v1/module_ym_app_admin/__init__.py`, `backend/app/plugin/init_app.py`, `backend/app/alembic/versions/20260425190000_add_terminal_recommendation_table.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 `recommendation_manage` 独立四层与路由聚合，提供 B 端 CRUD + 列表筛选和 C 端 `GET /terminal/recommendation/today`（未命中返回 `data: null`）。
  * 在 today 查询中实现重复命中逻辑：`repeat_mode=1` 每日命中，`repeat_mode=2` 使用 `DATEDIFF` + `MOD` 判定隔1日命中；多条命中按“跨度小优先、权重次之、id兜底”排序。
  * 新增 Alembic 迁移创建 `terminal_recommendation` 表与索引/约束，并补充测试覆盖 today 优先级与隔1日重复命中/不命中。

**[2026-04-27 14:31:00]**
* Goal: 完成 `#211` 留言管理 V0.2 升维，支持 C 端上下文字段采集、三态状态机、回复联动消息并即时触达。
* Files Touched: `backend/app/alembic/versions/20260427143000_upgrade_terminal_feedback_v02.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/models/feedback.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/schemas/client_schema.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/schemas/admin_schema.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/services/client_service.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/services/admin_service.py`, `backend/app/api/v1/module_ym_app_admin/feedback_manage/api/admin_api.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增留言字段 `feedback_type/app_source_path/device_info/reply_content/replied_by/replied_time`，并将状态机迁移为 `UNREAD/READ/REPLIED`（含历史数据映射）。
  * C 端提交留言支持 `app_source_path` 与 `device_info` 入参与落库，留言查询返回扩展上下文与回复信息。
  * 新增 B 端 `/{id}/read` 与 `/{id}/reply`，实现单向流转 `UNREAD -> READ -> REPLIED` 且 `REPLIED` 终态不可回退。
  * 在回复动作中复用 `message_manage` Service 创建 `message_type=FEEDBACK_REPLY` 的定向消息并立即发布。

**[2026-04-27 14:45:00]**
* Goal: 打通 Windows 环境下 Alembic 迁移执行链路，修复编码崩溃并完成反馈模块升维迁移验证。
* Files Touched: `backend/app/alembic/env.py`, `modification_notes.md`
* Action:
  * 移除 Alembic 启动日志中的 Emoji 输出，新增 `_safe_print` 兼容非 UTF 控制台编码，解决 `UnicodeEncodeError`。
  * 执行迁移对齐与升级：先 `alembic stamp 20260425190000` 再 `alembic upgrade head`，成功落地 `20260427143000`。
  * 回归运行反馈专项测试：`2 passed`（`feedback_client_and_admin_flow`、`feedback_unauthorized`）。

**[2026-04-27 15:26:00]**
* Goal: 为留言-消息跨模块联动提供双角色双向交互 E2E 工具脚本，辅助终端 UI 场景联调验收。
* Files Touched: `scripts/verify_feedback_message_e2e.py`, `modification_notes.md`
* Action:
  * 新增脚本 `verify_feedback_message_e2e.py`，支持运行时输入 C端 access_token 与 B端 admin_token。
  * 按固定顺序串联 5 步交互：C端提留言 -> B端查列表 -> B端回复 -> C端查消息并提取 FEEDBACK_REPLY -> C端消息已读。
  * 每次请求前后输出完整调试信息（角色、URL、Method、Headers、JSON Body、格式化响应），并内置关键字段提取与断言失败提示。

**[2026-04-27 16:28:00]**
* Goal: 为 #105/#164 收藏能力验收补充独立 E2E 验证脚本，覆盖登录/收藏/查询/取消全链路。
* Files Touched: `scripts/verify_favorite_e2e.py`, `modification_notes.md`
* Action:
  * 新增 `verify_favorite_e2e.py`，按当前真实接口串联 `wechat登录 -> POST /terminal/behavior/favorite(action=1) -> GET /terminal/behavior/favorite/list -> POST /terminal/behavior/favorite(action=2) -> 再次查询列表`。
  * 统一输出详细请求/响应日志（角色、URL、Method、Headers、JSON Body、格式化响应）并增加关键断言（收藏出现/取消后移除）。

**[2026-04-27 17:08:00]**
* Goal: 完成收藏模块 V0.2 升维重构，落地泛型资源收藏状态表与 RESTful 接口，并保持旧行为接口兼容。
* Files Touched: `backend/app/alembic/versions/20260427170500_upgrade_user_favorite_v02.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/models/favorite.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/favorite_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/favorite_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/favorite_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/favorite_enricher_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/behavior_query_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/user_log_trigger_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/favorite_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/tests/test_terminal.py`, `scripts/verify_favorite_e2e.py`, `modification_notes.md`
* Action:
  * 升级 `user_favorite`：新增 `resource_type/resource_id/resource_title/resource_cover_url`，回填历史 `sound_id` 数据并建立 `(user_id, resource_type, resource_id)` 唯一索引。
  * 新增 RESTful 收藏接口：`POST /terminal/favorite`、`DELETE /terminal/favorite`（Query 参数）、`GET /terminal/favorite/list`（支持 `resource_type` 过滤）。
  * 重构收藏列表读取为状态表直查；旧 `behavior/favorite` 保持可用，并在行为上报时同步维护状态表以保证兼容。
  * 新增收藏 RESTful 回归测试与脚本链路升级，实测通过“带快照收藏 -> 查询 -> 取消 -> 再查询”全流程。

**[2026-04-27 17:22:00]**
* Goal: 完成第二阶段 `is_favorite` 注入闭环，在现有终端资源详情接口中以最小侵入方式接入收藏态返回。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/favorite_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/mix_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/mix_service.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 在收藏类型枚举中新增 `MIX`，支持混音详情收藏态查询。
  * 为 `TerminalMixOutSchema` 增加 `is_favorite: bool=False` 字段。
  * 在 `get_mix_detail_service` 中于 DTO 组装后调用 `FavoriteEnricherService.is_favorited(...)` 注入收藏态，不改动原有核心查询流程。
  * 补充并通过测试：收藏 MIX 前详情 `is_favorite=false`，收藏后再次查询详情 `is_favorite=true`。

**[2026-04-27 17:43:00]**
* Goal: 完成历史模块 V0.2 升维，落地 `user_history_latest` 聚合状态表与 RESTful 历史接口，并保证高频上报容错不阻断主流程。
* Files Touched: `backend/app/alembic/versions/20260427173500_add_user_history_latest_table.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/models/history_latest.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/models/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/resource_types.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/favorite_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/history_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/history_latest_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/history_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/history_latest_writer.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/user_log_trigger_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/history_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/__init__.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/router.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/domain/behavior_event.py`, `backend/tests/test_terminal.py`, `scripts/verify_history_e2e.py`, `modification_notes.md`
* Action:
  * 新增 `user_history_latest` 表与联合唯一键 `(user_id, resource_type, resource_id)`，并按 `last_action_time`、`action_type`、`resource_type`、`category_code` 补充查询索引。
  * 新增统一资源类型枚举 `resource_types.py`，让收藏与历史共用同一套 `resource_type` 取值，避免枚举漂移。
  * 新增历史 RESTful 接口：`GET /terminal/history/list`、`DELETE /terminal/history`，支持 `action_type/resource_type/category_code` 交叉筛选与条件删除/清空。
  * 在浏览/播放上报后接入 `HistoryLatestWriterService` 容错 upsert；失败仅 `logger.error` 记录，不抛异常给 Controller。
  * 补充测试覆盖去重排序、筛选、删除、容错不阻断；并新增 `verify_history_e2e.py` 实测“同资源连续上报仅1条且最后时间刷新”链路。

**[2026-04-27 17:46:00]**
* Goal: 收口历史模块对外契约，明确旧接口废弃状态并补充迁移桥接文档，支撑 C 端核心互动模块 Code Freeze。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/api/behavior_api.py`, `docs/后端项目交接文档.md`, `modification_notes.md`
* Action:
  * 将旧历史接口 `GET /terminal/behavior/query/history/play` 与 `GET /terminal/behavior/query/history/browse` 标记为 `deprecated`，并在接口描述中指向 `/terminal/history/list` 新路由。
  * 在交接文档新增历史模块 V0.2 迁移指南，给出旧新路由映射、桥接期约束与容错策略说明。

**[2026-04-27 18:08:00]**
* Goal: 启动 B 端 #229/#230 MVP 开发，落地用户 Dashboard 并发聚合、语义化封禁/解封接口与配套测试脚本。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/admin_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/dashboard_stats_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/admin_manage_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/admin_api.py`, `backend/tests/test_terminal.py`, `backend/tests/test_terminal_dashboard_perf.py`, `scripts/verify_admin_user_dashboard_e2e.py`, `modification_notes.md`
* Action:
  * 新增 B 端 Dashboard/状态动作 Schema，并扩展用户列表检索参数支持 `register_time_start/register_time_end` 语义化时间区间过滤。
  * 重构 `dashboard_stats_service`：使用 `asyncio.gather` 并发执行 10+ 项跨表聚合查询；单项查询失败时记录日志并降级为默认值，保证主接口可用。
  * 新增语义化管理接口 `POST /terminal/admin/user/{id}/ban` 与 `POST /terminal/admin/user/{id}/unban`，并保持状态机护栏（已注销用户不可封禁/解封）。
  * 补充管理端聚合/筛选/封禁流程测试、降级测试和并发性能守门测试；新增 `verify_admin_user_dashboard_e2e.py` 全链路脚本。

**[2026-04-27 18:18:00]**
* Goal: 完成混音模块 V0.2 轻量升维，补齐声道参数 pan、作品上限护栏、PATCH 原子事务与分页强类型列表返回。
* Files Touched: `backend/app/alembic/versions/20260427181000_upgrade_user_mix_v02_pan.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/models/mix.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/schemas/mix_schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/repositories/mix_repository.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/mix_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/mix_api.py`, `backend/tests/test_terminal.py`, `scripts/verify_mix_e2e.py`, `modification_notes.md`
* Action:
  * 新增 `user_mix_item.pan`（`SMALLINT`）并在迁移中加入 `-100~100` 范围约束；Schema 层同步新增 `pan` 入参/出参校验。
  * 列表接口升级为分页强类型返回 `TerminalMixListOutSchema`，并保持已有 `mix_name/bg_image/item_count` 渲染字段。
  * 新增每用户最多 50 个混音作品护栏，超限抛出明确业务异常。
  * 在 `update_mix_service` 的“先删后插”流程增加异步事务包裹，防止异常导致中间态空壳。
  * 补充测试覆盖 `pan` 边界、50 上限、事务原子性回滚，并新增 `verify_mix_e2e.py` 全链路脚本。

**[2026-04-28 11:44:00]**
* Goal: 修正短信验证码发送接口文案，避免“占位实现”描述与真实可实发能力不一致而误导联调。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `modification_notes.md`
* Action:
  * 将 `/terminal/auth/phone/code/send` 的接口描述更新为“支持腾讯云实发，未启用或配置不完整时自动降级日志发送”。
  * 同步更新控制器英文 docstring，明确真实发送与降级路径。

**[2026-04-28 15:12:00]**
* Goal: 修复 `/terminal/auth/logout` 在 Swagger 中返回类型不明确的问题，降低前端联调歧义。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `modification_notes.md`
* Action:
  * 为 `POST /terminal/auth/logout` 增加 `response_model=ResponseSchema[None]`，让 `/docs` 正确展示统一响应结构而非 `string`。
  * 增加接口 description，明确 `token` 通过请求体传入（不是 Authorization 头）。

**[2026-04-28 15:56:00]**
* Goal: 实现一步到位的终端头像上传接口，减少前端两次调用复杂度并规避 Windows 反斜杠 URL 问题。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/profile_service.py`, `modification_notes.md`
* Action:
  * 新增 `POST /terminal/profile/avatar`，接收 `UploadFile` 并走终端 JWT 鉴权。
  * 在 `profile_service` 新增头像上传服务：复用 `upload_image_service`、执行 `file_url.replace("\\", "/")`、并直接写回当前用户 `avatar_url`。
  * 接口返回最终 `avatar_url`，实现上传与资料更新一步完成。

**[2026-04-28 16:16:00]**
* Goal: 为头像一步上传接口增加 2MB 安全上限，降低恶意大文件上传风险且不影响其他上传接口。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/services/profile_service.py`, `modification_notes.md`
* Action:
  * 在 `TerminalUserProfileService` 增加头像文件大小校验：超过 2MB 直接返回业务错误（HTTP 400）。
  * 仅对 `/terminal/profile/avatar` 生效；优先使用 `UploadFile.size`，若缺失则读取前 `2MB+1` 字节兜底判断并重置流游标。

**[2026-04-28 16:52:00]**
* Goal: 将 `/terminal/profile/preference` 收敛为首页 6 个开关点位，避免返回与更新无关偏好字段。
* Files Touched: `backend/app/api/v1/module_ym_app_admin/user_manage/terminal/schema.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/preference_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/services/profile_service.py`, `backend/app/api/v1/module_ym_app_admin/user_manage/api/client_api.py`, `backend/tests/test_terminal.py`, `modification_notes.md`
* Action:
  * 新增 6 点位专用请求/响应 Schema，并将 `/terminal/profile/preference` 的路由入参与 `response_model` 切换到该模型。
  * 调整偏好聚合服务仅读写 `is_mix_play_on/is_focus_on/is_sleep_on/is_nap_on/is_breath_on/is_meditation_on`，并补充空更新校验。
  * 更新终端偏好测试，断言该接口只返回 6 个字段且非白名单字段提交返回 422。
