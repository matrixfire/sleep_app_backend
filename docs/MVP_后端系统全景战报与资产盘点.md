# MVP 后端系统全景战报与资产盘点

> **报告日期**：2026-04-27
> **审计范围**：`backend/app/api/v1/module_ym_app_admin` 及全工程业务代码边界
> **报告定位**：战略暂停期的高层 Review 材料，面向业务大局观，非代码级审查

---

## 一、全局业务领域划分（Domain Inventory）

`module_ym_app_admin` 目前下辖 **6 个子领域 + 2 个模型占位区**：

| # | 子领域 | 核心职责 | 成熟度 |
|---|---|---|---|
| 1 | **user_manage** | C端用户全生命周期：登录鉴权、个人资料、五大功能（睡眠/小憩/呼吸/专注/冥想）的偏好与记录、混音、收藏、历史、行为日志、后台 Dashboard | **生产级** |
| 2 | **message_manage** | 运营端消息推送（广播/定向）+ C端消息列表与已读回执 | **闭环** |
| 3 | **feedback_manage** | C端用户留言反馈 + B端查看/回复/状态流转 | **闭环** |
| 4 | **device_manage** | 终端设备台账绑定与状态管理 | **闭环** |
| 5 | **recommendation_manage** | 每日推荐内容的后台编排 + C端按日期/权重拉取 | **闭环** |
| 6 | **platform_settings** | 平台级配置中枢；目前仅 `daily_recommend` 子模块落地，其余为模型占位 | **半成品** |
| 7 | **sound_management** | 音频资源数据模型（5 张核心表 + 关联表），无 API/Service 层 | **仅建模** |
| 8 | **home_space** | 首页空间配置模型，无 API/Service 层 | **仅建模** |

---

## 二、核心战果清单（已落地的 MVP 闭环）

### 2.1 C 端（终端 APP）已闭环业务线

| 业务线 | 覆盖范围 | 鉴权方式 |
|---|---|---|
| **登录鉴权** | 微信小程序登录（openid）、手机号+验证码登录、SMS 短信服务 | `get_current_terminal_user` |
| **个人资料** | 昵称/头像/性别/生日读写，手机号绑定（占位） | `get_current_terminal_user` |
| **睡眠打卡** | 偏好设置 + 睡眠记录（开始/结束/时长/闹钟/轻唤醒/评分） | `get_current_terminal_user` |
| **小憩打卡** | 偏好设置 + 小憩记录（开始/结束/时长/闹钟/音量/震动） | `get_current_terminal_user` |
| **呼吸训练** | 偏好设置 + 呼吸记录（引导开关/时长/背景音） | `get_current_terminal_user` |
| **专注模式** | 偏好设置 + 专注记录（番茄钟参数/标签关联/完成状态） | `get_current_terminal_user` |
| **冥想练习** | 偏好设置 + 冥想记录（背景音/具体音频/完成状态） | `get_current_terminal_user` |
| **混音空间** | 混音创建/编辑/删除、混音项管理 | `get_current_terminal_user` |
| **收藏体系** | 多资源类型收藏（resource_type + resource_id）、快照封面/标题 | `get_current_terminal_user` |
| **历史记录** | 浏览/播放/收藏行为历史查询 | `get_current_terminal_user` |
| **行为触发** | 浏览/播放/收藏/分享/登录五种行为日志的自动写入 | `get_current_terminal_user` |
| **消息中心** | 消息列表拉取、已读标记 | `get_current_terminal_user` |
| **反馈留言** | 提交文字+图片反馈 | `get_current_terminal_user` |
| **设备绑定** | 设备序列号绑定与状态查看 | `get_current_terminal_user` |
| **每日推荐** | 按日期拉取当日推荐内容 | `get_current_terminal_user` |
| **文件上传** | 通用文件上传能力 | `get_current_terminal_user` |

### 2.2 B 端（管理后台）已闭环能力

| 能力 | 覆盖范围 | 鉴权方式 |
|---|---|---|
| **用户大盘 Dashboard** | 用户总量、活跃度、注册趋势等核心指标 | `AuthPermission` |
| **用户管理** | 用户列表/详情查看、封禁/解封流转 | `AuthPermission` |
| **混音管理** | 混音内容的后台审核与管理 | `AuthPermission` |
| **行为日志查询** | 全量用户行为日志检索与导出 | `AuthPermission` |
| **消息运营** | 消息创建/编辑/发布/下线/定向投放 | `AuthPermission` |
| **反馈回复** | 留言查看/状态流转（UNREAD→READ→REPLIED）/运营回复 | `AuthPermission` |
| **设备台账** | 全量设备查看与状态监控 | `AuthPermission` |
| **每日推荐编排** | 推荐内容创建/编辑/启停/日期排期/权重排序 | `AuthPermission` |

> **鉴权边界隔离状态**：经审计，C端与B端鉴权方式无交叉污染，`ROUTING_BOUNDARY.md` 规则得到执行。

---

## 三、业务代码的物理边界检查

`module_ym_app_admin` 并非孤岛。以下目录包含**实质性业务逻辑**，需纳入视野：

### 3.1 同级 API 模块

| 模块 | 路径 | 业务内容 |
|---|---|---|
| **module_system** | `api/v1/module_system/` | B端运营平台的用户/角色/部门/菜单/权限体系 — 这是整个后台的权限地基 |
| **module_common** | `api/v1/module_common/` | 文件上传、健康检查、**多端认证供应商**（微信/短信/Apple 登录的底层对接） |
| **module_monitor** | `api/v1/module_monitor/` | 缓存状态、在线用户、服务器资源监控 |

### 3.2 基础设施层（含业务耦合）

| 层 | 路径 | 关键能力 |
|---|---|---|
| **Core** | `app/core/` | `base_crud.py`（数据权限过滤）、`base_model.py`（软删除/审计字段）、`permission.py`（多策略数据授权）、`security.py`（JWT）、`http_limit.py`（限流含 WebSocket）、`redis_crud.py` |
| **Plugin** | `app/plugin/` | `module_task/`（定时任务调度）、`module_ai/`（AI 聊天 WebSocket 端点） |
| **Common** | `app/common/` | 业务枚举（`enums.py`）、全局常量（`constant.py`）、统一响应格式（`response.py`） |
| **微信核心** | `module_common/wechat_core/` | 小程序 token 刷新调度器、CGI Token 管理 |

### 3.3 数据库演进

`alembic/versions/` 已积累多轮迁移，涵盖：基础声音模型 → 终端用户体系 → 设备/反馈 → 消息系统 → 收藏/历史 → 推荐引擎 → 用户偏好升级（V0.2）。

> **结论**：如果只盯着 `module_ym_app_admin`，会低估系统的真实复杂度。微信认证链路（`wechat_core`）、权限地基（`module_system`）、定时任务框架（`module_task`）都是 MVP 的隐含依赖。

---

## 四、遗留技术债与待啃硬骨头

### 4.1 最大业务空白：音频资源管理

**现状**：`sound_management` 已建好 10+ 张表（sound / sound_audio / channel / category / reader / breath_sound / system_sound 及关联表），但 **API / Service / Schema 层全部为空**。

**影响**：
- 整个 APP 的核心内容（助眠音频、冥想引导、呼吸法声音）无法通过后台管理
- 睡眠/冥想/呼吸等功能中引用的 `bg_sound_id` 目前是"挂空指针"状态 — 没有后台录入，就没有内容可播
- 这是 **从 MVP 走向真实产品的最大瓶颈**

### 4.2 平台配置中枢未激活

`platform_settings` 下 `alarm`、`tag`、`feedback`、`message` 四个子目录仅有 model 文件，无业务逻辑：
- **tag 系统**：五大功能的标签体系（睡眠标签/专注标签等）无法后台配置
- **alarm 系统**：闹铃音管理未落地，睡眠闹钟功能所依赖的闹铃资源不可配置
- 这直接影响产品可运营性

### 4.3 手机号绑定链路

`TerminalPhoneBindPlaceholder` 类名已经说明一切 — 手机号绑定目前是占位实现。如果产品后续要推 App 端（非微信渠道），这是认证链路的缺口。

### 4.4 首页空间编排

`home_space` 仅有模型定义，无 API 层。首页展示逻辑（今日推荐、Banner、功能入口排序）目前无法通过后台动态配置，意味着每次调整需要发版。

### 4.5 AI 聊天模块

`plugin/module_ai/` 存在 WebSocket 聊天端点，但其与 `module_ym_app_admin` 的业务耦合程度、认证方式、以及与终端用户体系的整合状态需要专项评估。

### 4.6 潜在风险矩阵

| 风险项 | 严重度 | 紧急度 | 说明 |
|---|---|---|---|
| 音频资源后台管理缺失 | **P0** | 高 | 核心内容无管理入口，功能链路断链 |
| 标签/闹铃配置未落地 | **P1** | 中 | 影响功能可运营性与个性化深度 |
| 手机号绑定占位 | **P2** | 低（短期） | 微信渠道不受影响，App 渠道受阻 |
| 首页空间不可配置 | **P2** | 中 | 运营灵活性受限 |
| 历史数据积累后的性能 | **P3** | 观望 | 行为日志/记录表无分区/归档策略，中长期需关注 |

---

## 五、全景一句话总结

**MVP 已完成"骨架+循环"**：用户从登录到五大功能打卡到收藏/历史/反馈，B 端从 Dashboard 到用户/消息/推荐管理，主链路已通。

**下一程的关键跃迁是"内容造血"**：音频资源管理体系是当前最大的结构性空白，没有它，功能只是空壳；标签与闹铃配置次之，它们决定了产品的可运营深度。

---

*本报告由 AI 研发助手基于代码仓库实时扫描生成，仅供战略复盘参考。*
