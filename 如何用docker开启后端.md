**《FastapiAdmin 后端本地开发环境极速启动指南》**。你可以直接把这篇 Markdown 文档复制到你们团队的 Wiki 或项目的 `README_DEV.md` 中，新同事照着做，5分钟就能开始写代码！

---

# 🚀 FastapiAdmin 后端本地开发环境极速启动指南

**适用环境：** Windows 11 + `uv` (包管理器) + Docker Desktop

**架构思路：** 采用**混合流**开发模式。基础设施（MySQL、Redis）交给 Docker 运行，保持本机环境纯净；Python 业务代码通过本机的 `uv` 极速运行，方便代码断点调试和热更新。

## 🛠️ 环境准备

在开始之前，请确保你的 Win11 电脑已安装以下工具：

1. **Git**

2. **Docker Desktop** (并在后台运行中)

3. **Python >= 3.10**

4. **UV** (Rust 编写的极速 Python 包管理器，大幅提升安装依赖速度)

---

## 📦 步骤 1：获取代码

打开终端（PowerShell / CMD），拉取代码并进入后端目录：

Bash

```
git clone https://github.com/fastapiadmin/FastapiAdmin.git
cd FastapiAdmin\backend
```

---

## 🐳 步骤 2：使用 Docker 拉起数据库和缓存

为了避免在本地繁琐地安装和配置数据库，我们使用 Docker 一键启动，并配置了数据持久化。

1. 在 `backend` 目录下，新建文件 `docker-compose.dev.yml`，填入以下内容：

YAML

```
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    container_name: fastapi-mysql-dev
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: root          # 数据库 root 密码
      MYSQL_DATABASE: fastapiadmin       # 自动创建的数据库名
    ports:
      - "3306:3306"                      # 映射端口 (左侧为宿主机端口)
    volumes:
      - mysql_data:/var/lib/mysql        # 数据持久化卷
    command: --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci

  redis:
    image: redis:7.0
    container_name: fastapi-redis-dev
    restart: unless-stopped
    ports:
      - "6379:6379"                      # 映射端口
    volumes:
      - redis_data:/data                 # 数据持久化卷
    command: redis-server --appendonly yes

volumes:
  mysql_data:
  redis_data:
```

2. 启动基础服务（在后台静默运行）：

Bash

```
docker compose -f docker-compose.dev.yml up -d
```

*(日后如果不开发了，可以用 `docker compose -f docker-compose.dev.yml down` 停止容器，数据不会丢失。)*

---

## ⚙️ 步骤 3：配置环境变量

1. 复制一份本地开发配置文件：

DOS

```
copy env\.env.dev.example env\.env.dev
```

2. 打开 `env\.env.dev` 文件，修改**数据库**和**Redis**的连接配置如下：
   
   *(注意：在 Win 11 下，强烈建议将 `localhost` 改为 `127.0.0.1`，避免 IPv6 解析导致连接缓慢或失败)*

Ini, TOML

```
# ================= 核心修改区 =================
DATABASE_HOST = "127.0.0.1"          # 用 IP 替代 localhost
DATABASE_PORT = 3306                 
DATABASE_USER = "root"
DATABASE_PASSWORD = "root"           # 对应 docker-compose 里的密码
DATABASE_NAME = "fastapiadmin"       

# Redis配置
REDIS_ENABLE = True 
REDIS_HOST = "127.0.0.1"             # 用 IP 替代 localhost
REDIS_PORT = 6379                    
REDIS_USER = ""
REDIS_PASSWORD = ""                  # Docker 启动的 Redis 没设密码，留空
REDIS_DB_NAME = 1
# =========================================
```

---

## ⚡ 步骤 4：安装依赖与初始化数据库

利用 `uv` 极速初始化 Python 环境和数据库表结构：

Bash

```
# 1. 安装项目依赖
uv add -r requirements.txt

# 2. 生成数据库迁移脚本 (注意：一定要带上 -m 参数，见下方避坑指南)
uv run main.py revision -m "初始化迁移" --env=dev

# 3. 将表结构应用到 MySQL 数据库
uv run main.py upgrade --env=dev

# 4. 初始化系统基础数据（生成默认 admin 账号等）
uv run main.py init
```

---

## 🚀 步骤 5：启动后端服务

Bash

```
uv run main.py run
```

🎉 **大功告成！** * **API 接口文档地址:** `http://127.0.0.1:8001/api/v1/docs`

- **默认管理员账号:** `admin`

- **默认密码:** `123456`

---

## 🚨 常见报错与排坑指南（必看）

新同事在本地初始化时，最容易遇到以下两个坑，请对号入座：

### 坑位 1：初始化迁移时报错 `Got unexpected extra argument`

- **报错现象**：执行 `uv run main.py revision "初始化迁移" --env=dev` 时报错。

- **原因**：文档过时。代码中的 CLI 工具要求备注信息必须指定参数名。

- **解决方案**：加上 `-m` 参数即可：
  
  Bash
  
  ```
  uv run main.py revision -m "初始化迁移" --env=dev
  ```

### 坑位 2：连不上数据库 / 端口冲突 (Port already allocated)

- **报错现象**：启动后端时提示无法连接数据库/Redis，或者 `docker ps` 查看容器时，发现 `PORTS` 一栏没有成功映射（例如只显示 `3306/tcp` 而不是 `0.0.0.0:3306->3306/tcp`）。

- **原因**：你的电脑上运行着其他老项目（如 xadmin），占用了本机的 `3306` 或 `6379` 端口。

- **解决方案**（二选一）：
  
  1. **方案 A（推荐）**：停掉占用端口的老容器：
     
     Bash
     
     ```
     docker stop <老容器名字>
     docker compose -f docker-compose.dev.yml up -d --force-recreate
     ```
  
  2. **方案 B（新旧项目一起跑）**：修改端口映射。
     
     - 打开 `docker-compose.dev.yml`，将 `ports` 改为 `- "3307:3306"` 和 `- "6380:6379"`。重启容器。
     
     - 打开 `.env.dev`，同步修改 `DATABASE_PORT = 3307` 和 `REDIS_PORT = 6380`。

---


