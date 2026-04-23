# 睡眠冥想应用后端项目详细文档

## 项目概述

这是一个基于 **FastApiAdmin v2.0.0** 框架开发的睡眠冥想应用后端系统，主要为移动端（微信小程序）和运营管理端提供 API 服务。项目采用前后端分离架构，使用 FastAPI 作为后端框架，提供高性能后端服务。

## 核心特性

### 技术架构

- **后端框架**: FastAPI 0.115.2 + Uvicorn 0.30.6
- **编程语言**: Python 3.10+
- **数据库**:
  - MySQL 8.4+ (主要生产数据库)
  - PostgreSQL 17+ (备选)
  - SQLite (开发测试)
- **缓存**: Redis 7.1+
- **ORM**: SQLAlchemy 2.0.45
- **数据库迁移**: Alembic 1.15.1
- **认证授权**:
  - JWT (PyJWT 2.9.0)
  - 微信小程序登录
- **定时任务**: APScheduler 3.11.0
- **日志系统**: Loguru 0.7.3
- **文档自动生成**: Swagger/ReDoc
- **代码质量工具**: Ruff 0.14.13

### 项目结构

```
sleep_app_backend/
├── backend/                      # 后端工程目录
│   ├── app/                      # 应用核心代码
│   │   ├── alembic/             # 数据库迁移文件
│   │   ├── api/v1/              # API 路由
│   │   │   ├── module_system/   # 系统基础模块
│   │   │   ├── module_ym_app_admin/  # 睡眠应用核心业务模块
│   │   │   ├── module_monitor/  # 监控模块
│   │   │   ├── module_common/   # 通用模块
│   │   │   └── module_generator/ # 代码生成器
│   │   ├── common/              # 通用组件
│   │   ├── config/              # 配置管理
│   │   ├── core/                # 核心功能
│   │   ├── plugin/              # 插件系统
│   │   └── utils/               # 工具函数
│   ├── tests/                   # 测试文件
│   ├── sql/                     # SQL 脚本
│   ├── static/                  # 静态资源
│   ├── logs/                    # 日志文件
│   ├── env/                     # 环境配置
│   ├── main.py                  # 应用入口
│   ├── requirements.txt          # 依赖列表
│   └── pyproject.toml          # 项目配置
├── frontend/                    # 前端工程目录
├── devops/                      # 部署配置
├── docs/                        # 文档
├── deploy.sh                    # 部署脚本
├── rollback.sh                  # 回滚脚本
└── modification_notes.md        # 修改记录
```

## 核心业务模块

### 1. 睡眠应用核心模块 (`module_ym_app_admin`)

这是项目的核心业务模块，包含以下子模块：

#### 1.1 用户管理 (`user_manage`)

**终端用户管理 (`terminal/`)**

提供微信小程序用户的完整生命周期管理：

- **认证登录**
  - 微信小程序登录 (`POST /terminal/auth/login`)
  - 基于 code 换取 openid 和 session_key
  - 自动创建用户或更新登录信息

- **用户资料**
  - 获取用户资料 (`GET /terminal/profile`)
  - 更新用户资料 (`PUT /terminal/profile`)
  - 更新用户详情 (`PUT /terminal/user/update/{id}`)

- **用户统计看板**
  - 获取首页统计 (`GET /terminal/profile/dashboard`)
  - 包括：头部信息、睡眠统计、冥想统计、专注统计

- **用户行为记录**
  - 收藏行为触发 (`POST /terminal/behavior/favorite`)
  - 播放行为触发 (`POST /terminal/behavior/play`)
  - 浏览行为触发 (`POST /terminal/behavior/browse`)
  - 分享行为触发 (`POST /terminal/behavior/share`)

- **运营端管理**
  - 终端用户列表 (`GET /terminal/admin/user/list`)
  - 终端用户详情 (`GET /terminal/admin/user/detail/{id}`)
  - 在线用户筛选
  - 按注册来源筛选

**数据模型**:

```python
# 终端用户模型
class TerminalUserModel(BaseModel):
    id: int                      # 用户ID
    openid: str                  # 微信openid
    nickname: str | None         # 昵称
    avatar_url: str | None       # 头像URL
    gender: str                  # 性别 (0:未知, 1:男, 2:女)
    birthday: date | None        # 生日
    phone: str | None            # 手机号
    register_source: str | None  # 注册来源 (miniprogram等)
    status: str                  # 状态
    created_time: datetime       # 创建时间
    updated_time: datetime       # 更新时间
```

**路由边界规范**:

根据 `ROUTING_BOUNDARY.md` 文档，项目明确分离了终端侧和运营侧接口：

- **终端客户端**: `client_controller.py`
  - 使用 `get_current_terminal_user` 进行鉴权
  - 不使用 `AuthPermission(...)`

- **运营管理端**: `admin_controller.py`
  - 使用 `AuthPermission(...)` 进行权限控制
  - 不使用 `get_current_terminal_user`

#### 1.2 平台设置 (`platform_settings`)

**每日一言 (`daily_recommend/`)**

为用户提供每日的激励内容：

- **读取接口**
  - 获取今日推荐 (`GET /terminal/daily-recommend/today`)
  - 优先从数据库获取
  - 无数据时回退到内置 dummy 池
  - 返回标记 `is_dummy` 标识数据来源

**数据模型**:

```python
class DailyRecommendOutSchema:
    title: str                   # 标题
    content: str | None          # 内容
    image: str | None            # 图片
    author: str | None           # 作者
    source: str                  # 数据来源 (db/dummy)
    is_dummy: bool               # 是否为回退数据
    effect_date: date            # 生效日期
```

**其他设置子模块**:

- `alarm/` - 闹钟设置
- ``feedback/` - 用户反馈
- `message/` - 消息推送
- `tag/` - 标签管理

#### 1.3 音频内容管理 (`sound_management`)

管理应用中的各种音频内容：

- `breath_sound/` - 呼吸音效
- `category/` - 音频分类
- `channel/` - 音频频道
- `reader/` - 朗读者信息
- `sound/` - 音频内容

#### 1.4 主页空间 (`home_space`)

主页内容管理和展示配置。

### 2. 系统基础模块 (`module_system`)

提供系统级基础功能：

- **用户管理**: `auth/` - 运营端用户认证和权限
- **角色管理**: `role/` - 角色和权限配置
- **菜单管理**: `menu/` - 系统菜单结构
- **部门管理**: `dept/` - 组织架构
- **岗位管理**: `post/` - 岗位信息
- **字典管理**: `dict/` - 系统字典
- **配置管理**: `config/` - 系统配置
- **公告管理**: `notice/` - 系统公告
- **监控管理**: `monitor/` - 系统监控
- **任务管理**: `task/` - 定时任务
- **日志管理**: `log/` - 操作日志

### 3. 监控模块 (`module_monitor`)

- **在线用户**: 当前在线用户监控
- **服务器监控**: 服务器资源使用情况
- **缓存监控**: Redis 缓存状态

### 4. 代码生成器 (`module_generator`)

根据数据库表结构自动生成 CRUD 代码：

- 表结构导入
- 代码生成配置
- 前后端代码生成

## 数据库设计

### 核心数据表

基于 MySQL 的核心数据表包括：

1. **终端用户表** (`terminal_user`)
   - 存储微信小程序用户信息
   - 包含基本资料、注册来源、登录状态

2. **用户登录日志** (`user_login_log`)
   - 记录用户登录历史
   - 包含设备信息、IP地址、登录时间

3. **用户行为日志** (`user_behavior_log`)
   - 记录用户各种行为
   - 类型：收藏、播放、浏览、分享
   - 关联内容和用户

4. **用户偏好设置** (`user_preference`)
   - 存储用户个性化设置
   - 主页偏好、功能使用设置

5. **睡眠记录表** (`user_sleep_record`)
   - 用户睡眠数据记录
   - 包含时长、质量分、时间戳

6. **冥想记录表** (`user_meditation_record`)
   - 用户冥想练习记录
   - 时长、类型、完成状态

7. **专注记录表** (`user_focus_record`)
   - 用户专注练习记录
   - 时长、目标达成情况

8. **每日推荐表** (`daily_recommend`)
   - 每日激励内容
   - 支持按日期生效

### 数据库迁移

使用 Alembic 进行数据库版本管理：

```bash
# 生成迁移文件
python main.py revision --env=dev

# 应用迁移
python main.py upgrade --env=dev
```

## 认证授权体系

### 微信小程序认证

1. **登录流程**
   - 小程序调用 `wx.login()` 获取 code
   - 前端调用 `/terminal/auth/login` 传入 code
   - 后端用 code 换取 openid 和 session_key
   - 创建或更新用户信息
   - 生成 JWT token 返回

2. **Token 验证**
   - 使用 JWT 进行身份验证
   - Token 包含用户 ID 和过期时间
   - 中间件自动验证请求中的 token

### 运营端认证

- 基于 OAuth2 + JWT 的标准认证
- RBAC 权限控制模型
- 支持角色和数据权限

## 核心功能实现

### 用户在线状态管理

使用 Redis 维护用户在线状态：

- 登录时在 Redis 中注册会话
- 设置过期时间
- 提供在线状态查询接口
- 支持在线用户筛选

### 行为日志系统

统一的行为日志写入服务：

```python
# 支持的行为类型
class BehaviorType:
    FAVORITE = "favorite"  # 收藏
    PLAY = "play"          # 播放
    BROWSE = "browse"      # 浏览
    SHARE = "share"        # 分享
```

- 字段白名单过滤
- 必填字段校验
- 异步写入数据库
- 支持批量记录

### 统计数据聚合

首页统计看板实时计算：

- **睡眠统计**
  - 平均睡眠时长
  - 平均睡眠质量
  - 累计睡眠分钟数

- **冥想统计**
  - 平均冥想时长
  - 平均冥想次数
  - 累计冥想分钟数

- **专注统计**
  - 平均专注时长
  - 平均专注次数
  - 累计专注分钟数

## 开发指南

### 环境配置

在 `backend/env/` 目录下配置环境变量：

```bash
# .env.dev (开发环境)
DATABASE_URL=mysql+asyncmy://user:password@localhost:3306/database
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key
```

### 启动服务

```bash
# 开发环境
cd backend
uv run main.py run --env=dev

# 或使用传统方式
python main.py run --env=dev

# 生产环境
python main.py run --env=prod
```

### 插件化开发

项目支持插件化架构，新功能开发建议在 `backend/app/plugin/` 下进行：

1. 创建模块目录：`module_yourfeature`
2. 创建子目录结构
3. 编写 controller、model、schema、service、crud
4. 系统自动发现并注册路由

### 代码规范

- 遵循 PEP8 规范
- 使用 Ruff 进行代码格式化
- 所有 API 必须添加权限控制
- 统一使用 Schema 进行数据验证
- 所有接口必须记录日志

### 测试

```bash
# 运行测试
cd backend
pytest tests/

# 当前测试覆盖：24 项测试用例全部通过
```

主要测试模块：
- `tests/test_terminal.py` - 终端用户相关功能测试

## 部署方案

### Docker 部署

项目提供 Docker 容器化部署方案：

```bash
# 一键部署
chmod +x deploy.sh
./deploy.sh

# 查看日志
./deploy.sh logs

# 停止服务
./deploy.sh stop

# 重启服务
./deploy.sh restart

# 更新代码
./deploy.sh update
```

### 部署架构

- Nginx 反向代理
- FastAPI 应用服务
- MySQL 数据库
- Redis 缓存服务

## 最近开发进展

根据 `modification_notes.md` 记录：

### 2026-04-21 开发成果

1. **平台用户管理**
   - 完成终端用户列表/详情接口
   - 实现在线状态筛选
   - 注册来源落库记录

2. **用户详情聚合**
   - 实现详情接口聚合基础信息
   - 整合主页偏好与功能使用设置
   - 修复详情链路结构问题

3. **行为日志系统**
   - 完成四类行为日志触发写入
   - 提供触发接口与回归测试

4. **每日一言功能**
   - 完成终端读取接口
   - 实现数据库优先、dummy 回退机制
   - 接入终端鉴权路由链路

5. **路由边界拆分**
   - 隔离终端与运营路由实现
   - 增加防串用护栏
   - 建立路由边界规范

6. **首页统计看板**
   - 实现终端首页统计看板接口
   - 提供用户头部信息与三类聚合数据

## 技术亮点

### 1. 路由边界隔离

项目创新性地将终端侧和运营侧接口物理分离：

- 避免认证依赖混用
- 清晰的代码职责划分
- 防止权限绕过风险

### 2. 统一响应格式

所有接口使用统一的响应格式：

```python
SuccessResponse(data=result)
ErrorResponse(message="错误信息")
```

### 3. 异步架构

- 全异步数据库操作（asyncmy、asyncpg）
- 异步 Redis 操作
- 高并发处理能力

### 4. 灵活的数据库支持

- 支持多种数据库（MySQL、PostgreSQL、SQLite）
- 统一的 ORM 接口
- 便捷的环境切换

### 5. 智能回退机制

每日一言等关键功能内置回退数据：
- 数据库优先
- 无数据时自动回退
- 保证服务可用性

## 扩展性设计

### 插件系统

- 自动发现和注册插件
- 支持多层级嵌套
- 模块化管理

### 代码生成器

- 基于表结构生成 CRUD
- 前后端代码同步生成
- 大幅提升开发效率

### 配置化设计

- 环境隔离配置
- 热加载支持
- 灵活的参数配置

## 性能优化

1. **Redis 缓存**
   - 用户会话管理
   - 热点数据缓存
   - 分布式锁支持

2. **数据库优化**
   - 索引优化
   - 连接池管理
   - 异步查询

3. **接口限流**
   - 防止恶意请求
   - 保护系统稳定性

## 安全机制

1. **认证授权**
   - JWT Token 认证
   - RBAC 权限控制
   - 微信签名验证

2. **数据安全**
   - 密码加密存储
   - SQL 注入防护
   - XSS 防护

3. **审计日志**
   - 操作日志记录
   - 登录日志追踪
   - 行为日志审计

## 未来规划

基于当前开发进展，未来可能的功能扩展：

1. **数据可视化**
   - 用户行为分析
   - 睡眠质量趋势
   - 使用习惯洞察

2. **智能推荐**
   - 基于 AI 的内容推荐
   - 个性化内容推送

3. **社交功能**
   - 用户社区
   - 分享互动
   - 好友系统

4. **健康分析**
   - 睡眠健康评估
   - 改善建议推送
   - 健康报告生成

## 常见问题

### Q: 如何添加新的终端接口？

A: 在 `module_ym_app_admin` 对应子模块下的 `client_controller.py` 中添加接口，使用 `get_current_terminal_user` 进行鉴权。

### Q: 如何配置微信小程序？

A: 在环境配置文件中设置微信小程序的 AppID 和 AppSecret。

### Q: 如何处理数据库迁移？

A: 使用 Alembic 工具，运行 `python main.py revision` 和 `python main.py upgrade`。

### Q: 如何进行本地测试？

A: 修改环境配置为开发数据库，运行 `python main.py run --env=dev` 启动服务。

## 联系与支持

- 项目基于 FastApiAdmin v2.0.0
- 官方文档：https://service.fastapiadmin.com
- GitHub: https://github.com/fastapiadmin/FastapiAdmin
- Gitee: https://gitee.com/fastapiadmin/FastapiAdmin

---

**文档版本**: 1.0
**最后更新**: 2026-04-22
**项目状态**: 活跃开发中
