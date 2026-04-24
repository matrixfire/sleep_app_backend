# Sleep App Backend 项目架构解析

## 1. 项目概览

这是一个基于 **FastAPI + SQLAlchemy** 的睡眠健康应用后端系统，为「一眠科技」的微信小程序提供 API 服务。项目采用模块化架构，支持异步数据库操作、JWT 认证、微信小程序登录、AI 对话等功能。

**技术栈核心：**
| 技术 | 版本 | 用途 |
|------|------|------|
| Python | >= 3.10 | 运行环境 |
| FastAPI | 0.115.2 | Web 框架 |
| SQLAlchemy | 2.0.45 | ORM |
| MySQL | 8.0 | 主数据库（也支持 PostgreSQL/SQLite） |
| Redis | 7.0 | 缓存/会话/限流 |
| PyJWT | 2.9.0 | 认证令牌 |
| APScheduler | 3.11.0 | 定时任务 |
| OpenAI/LangChain | - | AI 大模型集成 |
| Uvicorn | 0.30.6 | ASGI 服务器 |

---

## 2. 项目目录结构

```
backend/
├── main.py                          # 应用入口（Typer CLI）
├── alembic.ini                      # 数据库迁移配置
├── pyproject.toml                   # 项目元数据 & 依赖
├── requirements.txt                 # 依赖清单
├── docker-compose.dev.yml           # 开发环境 Docker 配置
│
├── app/                             # ========== 核心应用代码 ==========
│   ├── config/                      # 配置层
│   │   ├── setting.py               #   Pydantic Settings 配置类
│   │   └── path_conf.py             #   路径常量
│   │
│   ├── core/                        # 基础设施层
│   │   ├── database.py              #   数据库引擎 & 会话工厂
│   │   ├── security.py              #   JWT 认证 & OAuth2
│   │   ├── base_model.py            #   ORM 基类 (ModelMixin, UserMixin)
│   │   ├── base_crud.py             #   通用 CRUD 基类
│   │   ├── base_schema.py           #   Pydantic Schema 基类
│   │   ├── redis_crud.py            #   Redis 操作封装
│   │   ├── middlewares.py           #   中间件 (CORS, 请求日志, GZip)
│   │   ├── exceptions.py            #   全局异常处理
│   │   ├── permission.py            #   RBAC 权限验证
│   │   ├── dependencies.py          #   FastAPI 依赖注入
│   │   ├── discover.py              #   动态路由发现
│   │   ├── ap_scheduler.py          #   定时任务调度
│   │   ├── http_limit.py            #   请求限流
│   │   ├── logger.py                #   日志配置 (loguru)
│   │   └── validator.py             #   自定义验证器
│   │
│   ├── common/                      # 共享常量 & 枚举
│   │   ├── enums.py                 #   枚举定义
│   │   └── response.py              #   统一响应模型
│   │
│   ├── utils/                       # 工具函数
│   │   ├── common_util.py           #   通用工具
│   │   └── ...                      #   (加密、时间、字符串等)
│   │
│   ├── api/v1/                      # ========== API 路由层 ==========
│   │   ├── module_common/           # 公共模块
│   │   │   ├── health/              #   健康检查
│   │   │   ├── file/                #   文件上传/下载
│   │   │   ├── identity/            #   第三方身份认证
│   │   │   └── wechat_core/         #   微信小程序核心
│   │   │
│   │   ├── module_system/           # 系统管理模块（后台管理）
│   │   │   ├── auth/                #   登录认证
│   │   │   ├── user/                #   用户管理
│   │   │   ├── role/                #   角色管理
│   │   │   ├── dept/                #   部门管理
│   │   │   ├── menu/                #   菜单管理
│   │   │   ├── permission/          #   权限管理
│   │   │   ├── dict/                #   数据字典
│   │   │   ├── params/              #   系统参数
│   │   │   └── log/                 #   操作日志
│   │   │
│   │   ├── module_monitor/          # 系统监控模块
│   │   │   ├── cache/               #   缓存监控
│   │   │   ├── server/              #   服务器状态
│   │   │   └── online/              #   在线用户
│   │   │
│   │   └── module_ym_app_admin/     # ========== 睡眠应用业务模块 ==========
│   │       ├── user_manage/         #   终端用户管理
│   │       ├── sound_management/    #   音频内容管理
│   │       ├── platform_settings/   #   平台设置
│   │       ├── home_space/          #   首页空间
│   │       ├── message_manage/      #   消息管理
│   │       ├── feedback_manage/     #   反馈管理
│   │       └── device_manage/       #   设备管理
│   │
│   ├── plugin/                      # ========== 插件层（动态路由） ==========
│   │   ├── init_app.py              #   FastAPI 应用初始化
│   │   ├── module_ai/               #   AI 对话模块
│   │   ├── module_task/             #   定时任务管理
│   │   ├── module_generator/        #   代码生成器
│   │   ├── module_application/      #   应用管理
│   │   └── module_example/          #   示例模块
│   │
│   ├── alembic/                     # 数据库迁移脚本
│   └── scripts/                     # 初始化数据脚本
│
├── env/                             # 环境配置文件
│   └── .env.dev                     # 开发环境变量
├── sql/                             # SQL 初始化脚本
│   ├── mysql/                       #   MySQL 建表脚本
│   └── postgres/                    #   PostgreSQL 建表脚本
├── static/                          # 静态资源
├── logs/                            # 日志输出
├── tests/                           # 测试
│   ├── conftest.py
│   ├── test_main.py
│   └── test_terminal.py
└── docs/                            # 文档
```

---

## 3. 应用启动流程

### 3.1 入口命令

```bash
python main.py run --env=dev    # 启动开发环境
python main.py run --env=prod   # 启动生产环境
python main.py revision --env=dev  # 生成数据库迁移脚本
python main.py upgrade --env=dev   # 应用数据库迁移
```

### 3.2 启动时序

```
main.py run
  │
  ├─ 1. 设置 ENVIRONMENT 环境变量
  ├─ 2. 加载 Settings 配置（读取 env/.env.dev）
  ├─ 3. 初始化日志系统 (loguru)
  ├─ 4. 显示启动横幅
  │
  └─ 5. uvicorn.run("main:create_app", factory=True)
         │
         └─ create_app()
              │
              ├─ a. 创建 FastAPI 实例（传入 lifespan）
              ├─ b. 注册全局异常处理器
              ├─ c. 注册中间件 (CORS → 请求日志 → GZip)
              ├─ d. 注册路由 (common, system, monitor, terminal, 动态路由)
              ├─ e. 挂载静态文件目录
              └─ f. 自定义 API 文档 (Swagger/ReDoc/LangJin)
```

### 3.3 生命周期 (lifespan)

应用启动时按顺序执行：

```
应用启动 (lifespan startup)
  │
  ├─ 1. 初始化数据库 (InitializeData.init_db)
  ├─ 2. 加载全局事件模块 (Redis 连接等)
  ├─ 3. 初始化 Redis 系统配置
  ├─ 4. 初始化 Redis 数据字典缓存
  ├─ 5. 启动定时任务调度器 (APScheduler)
  ├─ 6. 注册微信 CGI Token 定时刷新
  ├─ 7. 初始化请求限流器 (FastAPILimiter)
  └─ 8. 显示启动状态面板

应用关闭 (lifespan shutdown)
  │
  ├─ 1. 卸载全局事件模块
  ├─ 2. 关闭定时任务调度器
  └─ 3. 关闭请求限流器
```

---

## 4. 路由系统

项目有 **两套路由注册机制**：

### 4.1 静态路由（手动注册）

在 `app/plugin/init_app.py` 的 `register_routers()` 中手动导入并注册：

| 路由 | 前缀 | 说明 |
|------|------|------|
| `common_router` | `/api/v1/...` | 公共接口（健康检查、文件、微信认证） |
| `system_router` | `/api/v1/system/...` | 后台管理（用户/角色/部门/权限等） |
| `monitor_router` | `/api/v1/monitor/...` | 系统监控 |
| `terminal_router` | `/api/v1/terminal/...` | 终端用户（睡眠/冥想/专注等） |
| `terminal_message_router` | `/api/v1/terminal/message/...` | 消息管理 |
| `terminal_feedback_router` | `/api/v1/terminal/feedback/...` | 反馈管理 |
| `terminal_device_router` | `/api/v1/terminal/device/...` | 设备管理 |
| `WS_AI` | `/api/v1/ai/chat/ws` | AI 对话 WebSocket |

### 4.2 动态路由（自动发现）

通过 `app/core/discover.py` 实现：

```
扫描 app/plugin/ 下所有 module_* 目录
  → 查找其中的 controller.py 文件
    → 导入其中所有 APIRouter 实例
      → 按目录名生成前缀 (module_ai → /ai)
        → 自动注册到应用
```

当前动态路由模块：
| 目录 | 前缀 | 功能 |
|------|------|------|
| `module_ai` | `/ai` | AI 对话 |
| `module_task` | `/task` | 定时任务管理 |
| `module_generator` | `/generator` | 代码生成 |
| `module_application` | `/application` | 应用管理 |
| `module_example` | `/example` | 示例 |

### 4.3 限流

所有 HTTP 路由默认挂载限流依赖：**5 次 / 10 秒**。WebSocket 限流：**1 次 / 5 秒**。

---

## 5. 数据库设计

### 5.1 连接配置

- 支持 **MySQL**（默认）、**PostgreSQL**、**SQLite**
- 同时维护同步引擎 (`engine`) 和异步引擎 (`async_engine`)
- 连接池：大小 10，最大溢出 20，回收时间 1800s

### 5.2 ORM 基类

所有模型继承自 `ModelMixin`，自动包含以下通用字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | Integer (自增) | 主键 |
| `uuid` | String(64) | 全局唯一标识 |
| `status` | String(10) | 状态（0:启用 1:禁用） |
| `description` | Text | 备注/描述 |
| `created_time` | DateTime | 创建时间 |
| `updated_time` | DateTime | 更新时间（自动更新） |
| `is_deleted` | Integer | 软删除标记（0:未删除 1:已删除） |

继承 `UserMixin` 的模型额外包含：
| 字段 | 类型 | 说明 |
|------|------|------|
| `created_id` | Integer (FK→sys_user) | 创建人 |
| `updated_id` | Integer (FK→sys_user) | 更新人 |

### 5.3 核心数据模型

#### 系统管理表（module_system）
| 模型 | 表名 | 说明 |
|------|------|------|
| `UserModel` | `sys_user` | 后台管理员用户 |
| `RoleModel` | `sys_role` | 角色 |
| `DeptModel` | `sys_dept` | 部门 |
| `MenuModel` | `sys_menu` | 菜单 |
| `PermissionModel` | `sys_permission` | 权限 |
| `DictTypeModel` | `sys_dict_type` | 字典类型 |
| `DictDataModel` | `sys_dict_data` | 字典数据 |
| `ParamsModel` | `sys_params` | 系统参数 |
| `LogModel` | `sys_log` | 操作日志 |

#### 终端用户表（module_ym_app_admin）
| 模型 | 表名 | 说明 |
|------|------|------|
| `TerminalUserModel` | `terminal_user` | 终端用户 |
| `TerminalUserIdentityModel` | - | 用户身份（微信/手机/Apple） |
| `UserSleepRecordModel` | - | 睡眠记录 |
| `UserNapRecordModel` | - | 小憩记录 |
| `UserFocusRecordModel` | - | 专注记录 |
| `UserFocusRecordTagModel` | - | 专注记录标签 |
| `UserMeditationRecordModel` | - | 冥想记录 |
| `UserBreathRecordModel` | - | 呼吸训练记录 |
| `UserPreferenceModel` | - | 用户偏好设置 |
| `UserMixModel` / `UserMixItemModel` | - | 用户混音 |
| `UserFavoriteModel` | - | 用户收藏 |
| `UserBrowseLogModel` | - | 浏览日志 |
| `UserPlayLogModel` | - | 播放日志 |
| `UserFavoriteLogModel` | - | 收藏日志 |
| `UserShareLogModel` | - | 分享日志 |
| `UserLoginLogModel` | - | 登录日志 |

#### 音频内容表（sound_management）
| 模型 | 说明 |
|------|------|
| `SoundModel` | 音频/声音 |
| `CategoryModel` | 分类 |
| `ChannelModel` | 频道（睡眠/冥想/声音） |
| `BreathSoundModel` | 呼吸声音 |
| `ReaderModel` | 朗读者 |

#### 平台设置表（platform_settings）
| 模型 | 说明 |
|------|------|
| `DailyRecommendModel` | 每日推荐 |
| `AlarmModel` | 闹钟 |
| `TagModel` | 标签 |
| `MessageModel` | 消息 |
| `FeedbackModel` | 反馈 |

#### 设备表（device_manage）
| 模型 | 说明 |
|------|------|
| `TerminalDeviceModel` | 用户设备 |

---

## 6. 认证与授权

### 6.1 双套认证体系

| 认证方案 | 适用对象 | Token URL | 说明 |
|----------|----------|-----------|------|
| `OAuth2Schema` | 后台管理员 | `system/auth/login` | 用户名+密码登录 |
| `TerminalOAuth2Schema` | 终端用户 | `terminal/auth/wechat/login` | 微信小程序登录 |

### 6.2 JWT 令牌

- 算法：HS256
- Access Token 有效期：默认 30 分钟（当前测试环境 50x）
- Refresh Token 有效期：同上
- 支持滑动过期（用户操作时自动续期）
- 白名单路径（不需要认证）：`api/v1/auth/login`

### 6.3 终端用户登录流程

```
微信小程序 → wx.login() 获取 code
  → POST /terminal/auth/wechat/login {code}
    → 后端用 code 换取 openid（或 mock）
      → 查找/创建 TerminalUser
        → 生成 JWT Token 返回
```

也支持短信验证码登录（腾讯云 SMS）和 Apple 登录。

### 6.4 RBAC 权限系统

后台管理采用基于角色的访问控制：
- `sys_user` ↔ `sys_role`：多对多关系
- `sys_role` → `data_scope`：数据权限范围
  - 1: 仅本人
  - 2: 本部门
  - 3: 本部门及以下
  - 4: 全部数据
  - 5: 自定义
- `sys_permission`：细粒度 API 权限

---

## 7. 中间件

按注册顺序（从外到内执行）：

| 中间件 | 说明 |
|--------|------|
| `CustomCORSMiddleware` | 跨域支持，允许 `*` 域名访问 |
| `RequestLogMiddleware` | 请求/响应日志记录，追踪 session_id |
| `CustomGZipMiddleware` | 响应 GZip 压缩（最小 1000 字节，级别 9） |

---

## 8. 模块架构模式

每个业务模块遵循统一的分层模式：

```
module_xxx/
├── controller.py     # 路由层：定义 API 端点，调用 service
├── service.py        # 业务层：业务逻辑，调用 crud
├── crud.py           # 数据层：数据库 CRUD 操作
├── model.py          # 模型层：SQLAlchemy ORM 模型
└── schema.py         # 校验层：Pydantic 请求/响应模型
```

**新架构（部分模块已迁移）：**
```
module_xxx/
├── api/              # 路由层
├── services/         # 业务层
├── repositories/     # 数据层
├── models/           # 模型层（按业务域拆分）
├── schemas/          # 校验层
└── domain/           # 领域逻辑
```

---

## 9. 业务模块详解

### 9.1 用户管理 (user_manage)

**终端用户核心功能：**
- 用户注册/登录（微信、短信、Apple）
- 用户信息 CRUD
- 睡眠记录、小憩记录、专注记录、冥想记录、呼吸记录
- 用户偏好设置
- 用户混音（自定义声音组合）
- 用户收藏
- 行为日志（浏览、播放、收藏、分享、登录）

### 9.2 音频内容管理 (sound_management)

- **声音 (sound)**：音频文件管理
- **分类 (category)**：内容分类
- **频道 (channel)**：睡眠/冥想/声音三大频道
- **呼吸声音 (breath_sound)**：呼吸练习配乐
- **朗读者 (reader)**：音频朗读者信息

### 9.3 平台设置 (platform_settings)

- **每日推荐 (daily_recommend)**：每日内容推荐配置
- **闹钟 (alarm)**：闹钟设置
- **标签 (tag)**：内容标签
- **消息 (message)**：用户消息推送
- **反馈 (feedback)**：用户反馈处理

### 9.4 设备管理 (device_manage)

- 用户设备注册与追踪

### 9.5 消息管理 (message_manage)

- 系统消息推送
- 消息已读/未读状态

### 9.6 反馈管理 (feedback_manage)

- 用户反馈收集
- 反馈状态跟踪

### 9.7 首页空间 (home_space)

- 首页内容聚合

### 9.8 AI 对话 (plugin/module_ai)

- WebSocket 实时对话：`/api/v1/ai/chat/ws`
- 支持 OpenAI / DeepSeek / Anthropic 大模型
- 基于 LangChain / Agno 框架
- ChromaDB 知识库（RAG）

---

## 10. 配置体系

### 10.1 环境切换

通过 `--env` 参数切换环境，对应读取不同的 `.env` 文件：

```
--env=dev  → env/.env.dev
--env=prod → env/.env.prod
```

### 10.2 关键配置项

| 类别 | 关键配置 |
|------|----------|
| 服务 | HOST=0.0.0.0, PORT=8001, ROOT_PATH=/api/v1 |
| 数据库 | TYPE=mysql, HOST=127.0.0.1, PORT=3306, NAME=fastapiadmin |
| Redis | HOST=127.0.0.1, PORT=6379, DB=1 |
| JWT | ALGORITHM=HS256, TOKEN_TYPE=bearer |
| 微信 | APP_ID, APP_SECRET, MOCK_ENABLE=true |
| 腾讯短信 | SECRET_ID, SECRET_KEY, SDK_APP_ID |
| AI | OPENAI_BASE_URL, OPENAI_API_KEY, OPENAI_MODEL |

---

## 11. Docker 开发环境

`docker-compose.dev.yml` 提供两个服务：

```yaml
MySQL 8.0  → 端口 3306, 密码 root, 库 fastapiadmin
Redis 7.0  → 端口 6379, AOF 持久化
```

启动：`docker-compose -f docker-compose.dev.yml up -d`

---

## 12. 数据库迁移

使用 Alembic 管理数据库版本：

```bash
python main.py revision --env=dev  # 生成迁移脚本（自动检测模型变更）
python main.py upgrade --env=dev   # 应用迁移到最新版本
```

迁移脚本位于 `app/alembic/versions/`。

---

## 13. 请求处理流程

```
客户端请求
  │
  ├─ CORS 中间件（跨域处理）
  ├─ RequestLog 中间件（记录日志）
  ├─ GZip 中间件（响应压缩）
  │
  ├─ RateLimiter（限流检查，Redis）
  │
  ├─ 路由匹配
  │   ├─ 静态路由（手动注册）
  │   └─ 动态路由（自动发现）
  │
  ├─ 依赖注入
  │   ├─ JWT 认证（OAuth2Schema / TerminalOAuth2Schema）
  │   ├─ RBAC 权限校验
  │   └─ 数据库会话注入
  │
  ├─ Controller（参数校验 → 调用 Service）
  │   └─ Service（业务逻辑 → 调用 CRUD）
  │       └─ CRUD（SQLAlchemy 数据库操作）
  │
  └─ 统一响应格式
      ├─ SuccessResponse: {"code": 200, "msg": "成功", "data": ...}
      └─ ErrorResponse:   {"code": xxxxx, "msg": "错误信息", "data": ...}
```

---

## 14. 关键设计模式

### 14.1 软删除
所有模型通过 `is_deleted` 字段实现软删除，查询时使用 `Model.active()` 过滤已删除记录。

### 14.2 统一响应
所有 API 返回统一 JSON 格式，包含 `code`、`msg`、`data` 三个字段。

### 14.3 依赖注入
通过 FastAPI 的 `Depends()` 机制注入数据库会话、当前用户、权限校验等。

### 14.4 动态路由发现
插件模块（`app/plugin/module_*`）只需在 `controller.py` 中定义 `APIRouter` 实例即可自动注册，无需手动导入。

### 14.5 配置缓存
使用 `@lru_cache` 缓存 Settings 实例，环境切换时调用 `cache_clear()` 重置。

---

## 15. 开发指南

### 启动开发环境

```bash
# 1. 启动数据库和 Redis
docker-compose -f docker-compose.dev.yml up -d

# 2. 启动后端服务
python main.py run --env=dev

# 3. 访问 API 文档
# Swagger UI: http://localhost:8001/api/v1/docs
# ReDoc:      http://localhost:8001/api/v1/redoc
```

### 新增业务模块

1. 在 `app/api/v1/module_ym_app_admin/` 下创建目录
2. 添加 `model.py`、`schema.py`、`crud.py`、`service.py`、`controller.py`
3. 在 `app/plugin/init_app.py` 的 `register_routers()` 中注册路由
4. 运行 `python main.py revision --env=dev` 生成迁移
5. 运行 `python main.py upgrade --env=dev` 应用迁移

### 新增插件模块（自动发现）

1. 在 `app/plugin/` 下创建 `module_xxx/` 目录
2. 在其中创建 `controller.py` 并定义 `APIRouter` 实例
3. 路由会自动注册到 `/xxx` 前缀下
