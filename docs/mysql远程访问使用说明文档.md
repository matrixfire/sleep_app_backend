# MySQL 远程访问使用指南

本文档说明如何从本地 Windows 机器远程访问腾讯云服务器上的 MySQL 数据库。

---

## 目录

- [前提条件](#前提条件)
- [用户类型说明](#用户类型说明)
- [sc 用户（只读）使用说明](#sc-用户只读使用说明)
- [root 用户远程访问说明](#root-用户远程访问说明)
- [常用可视化工具配置](#常用可视化工具配置)
- [故障排查](#故障排查)
- [安全建议](#安全建议)

---

## 前提条件

### 1. 确认端口映射

查看 `docker-compose.yaml` 配置：

```yaml
mysql:
  ports:
    - "8006:3306"   # 服务器 8006 → 容器内 3306
```

### 2. 确认腾讯云安全组已开放端口

登录 [腾讯云控制台](https://console.cloud.tencent.com/cvm/security) → 安全组 → 入站规则：

| 类型 | 协议/端口 | 来源 | 策略 |
|------|-----------|------|------|
| 自定义 | TCP:8006 | 0.0.0.0/0 | 允许 |

### 3. 获取服务器公网 IP

```bash
# 在服务器上执行
curl ifconfig.me
```

---

## 用户类型说明

### sc 用户（推荐日常使用）

| 权限 | 说明 |
|------|------|
| ✅ 查询数据 | `SELECT` |
| ❌ 修改数据 | `INSERT`, `UPDATE`, `DELETE` |
| ❌ 删除数据/表/库 | `DROP`, `TRUNCATE` |
| ❌ 修改配置 | `SET GLOBAL` |
| ❌ 管理用户 | `CREATE USER`, `DROP USER` |

**适用场景**：数据查询、报表查看、开发调试

---

### root 用户（仅限紧急情况）

| 权限 | 说明 |
|------|------|
| ✅ 所有权限 | 包括删除数据库、修改配置、管理用户 |

**适用场景**：数据库管理、紧急救援、权限配置

**⚠️ 警告**：root 用户远程访问存在高风险，仅在必要时启用！

---

## sc 用户（只读）使用说明

### 创建 sc 用户

```bash
# 1. 进入 MySQL 容器
docker exec -it mysql mysql -u root -pSc123456
```

```sql
-- 2. 创建用户
CREATE USER 'sc'@'%' IDENTIFIED BY 'Sc123456';

-- 3. 授予只读权限
GRANT SELECT ON fastapiadmin.* TO 'sc'@'%';

-- 4. 刷新权限
FLUSH PRIVILEGES;

-- 5. 验证权限
SHOW GRANTS FOR 'sc'@'%';

-- 6. 退出
EXIT;
```

### 验证 sc 用户权限

```bash
# 测试查询（应成功）
docker exec -it mysql mysql -u sc -pSc123456 -e "SELECT 1;"

# 测试插入（应失败）
docker exec -it mysql mysql -u sc -pSc123456 -e "INSERT INTO fastapiadmin.users VALUES (1, 'test');"
# 预期输出：ERROR 1142 (42000): INSERT command denied
```

### sc 用户连接信息

| 配置项 | 值 |
|--------|-----|
| 主机 | `<腾讯云服务器公网 IP>` |
| 端口 | `8006` |
| 用户名 | `sc` |
| 密码 | `Sc123456` |
| 数据库 | `fastapiadmin` |

---

## root 用户远程访问说明

### ⚠️ 风险提示

启用 root 远程访问前，请确认：

- [ ] 已设置强密码
- [ ] 安全组已限制来源 IP（可选但推荐）
- [ ] 了解误操作可能导致数据丢失

### 启用 root 远程访问

```bash
# 1. 进入 MySQL 容器
docker exec -it mysql mysql -u root -pSc123456
```

```sql
-- 2. 允许 root 从任意 IP 连接
UPDATE mysql.user SET host = '%' WHERE user = 'root';

-- 3. 或者创建新的远程 root 用户（推荐）
CREATE USER 'root_remote'@'%' IDENTIFIED BY 'YourStrongPassword123!';
GRANT ALL PRIVILEGES ON *.* TO 'root_remote'@'%' WITH GRANT OPTION;

-- 4. 刷新权限
FLUSH PRIVILEGES;

-- 5. 验证
SELECT user, host FROM mysql.user WHERE user = 'root';
-- 或
SELECT user, host FROM mysql.user WHERE user = 'root_remote';

-- 6. 退出
EXIT;
```

### root 用户连接信息

| 配置项 | 值 |
|--------|-----|
| 主机 | `<腾讯云服务器公网 IP>` |
| 端口 | `8006` |
| 用户名 | `root` 或 `root_remote` |
| 密码 | `<你的 root 密码>` |
| 数据库 | `fastapiadmin`（可选） |

### 禁用 root 远程访问

```bash
docker exec -it mysql mysql -u root -pSc123456
```

```sql
-- 限制 root 只能本地访问
UPDATE mysql.user SET host = 'localhost' WHERE user = 'root';
FLUSH PRIVILEGES;

-- 或删除远程用户
DROP USER 'root_remote'@'%';
FLUSH PRIVILEGES;
```

---

## 常用可视化工具配置

### Navicat

```
1. 点击"连接" → "MySQL"
2. 填写连接信息：
   - 连接名：腾讯云 MySQL
   - 主机：<服务器公网 IP>
   - 端口：8006
   - 用户名：sc (或 root)
   - 密码：<对应密码>
3. 点击"连接测试"
4. 成功后点击"确定"
```

### MySQL Workbench

```
1. 点击"+" 新建连接
2. 填写连接信息：
   - Connection Name: TencentCloud MySQL
   - Connection Method: Standard (TCP/IP)
   - Hostname: <服务器公网 IP>
   - Port: 8006
   - Username: sc (或 root)
   - Password: <对应密码>
3. 点击"Test Connection"
4. 成功后点击"OK"
```

### DBeaver

```
1. 点击"数据库" → "新建数据库连接"
2. 选择"MySQL" → "下一步"
3. 填写连接信息：
   - Host: <服务器公网 IP>
   - Port: 8006
   - Database: fastapiadmin
   - Username: sc (或 root)
   - Password: <对应密码>
4. 点击"测试连接"
5. 成功后点击"完成"
```

### VS Code (MySQL 插件)

```
1. 安装 "MySQL" 插件
2. 打开侧边栏 MySQL 图标
3. 点击"+" 添加连接
4. 填写连接信息：
   - name: TencentCloud
   - host: <服务器公网 IP>
   - port: 8006
   - user: sc (或 root)
   - password: <对应密码>
5. 点击连接
```

---

## 故障排查

### 问题 1：连接超时

```bash
# 1. 测试端口是否开放
telnet <服务器 IP> 8006

# Windows PowerShell
Test-NetConnection <服务器 IP> -Port 8006
```

**解决方案**：
- 检查腾讯云安全组是否开放 8006 端口
- 确认 MySQL 容器正在运行：`docker compose ps mysql`

### 问题 2：Access denied for user

```bash
# 检查用户是否存在
docker exec -it mysql mysql -u root -pSc123456 -e "SELECT user, host FROM mysql.user;"
```

**解决方案**：
- 确认用户已创建
- 确认 host 字段包含 `%`
- 执行 `FLUSH PRIVILEGES;`

### 问题 3：中文乱码

**解决方案**：在连接字符串中添加字符集参数：

```
jdbc:mysql://<IP>:8006/fastapiadmin?useUnicode=true&characterEncoding=utf8
```

或在 Navicat 中：
```
高级 → 字符集 → utf8mb4
```

### 问题 4：容器重启后无法连接

```bash
# 检查容器状态
docker compose ps mysql

# 查看 MySQL 日志
docker compose logs mysql
```

**说明**：只要数据卷 `/opt/ym_backend_data/mysql_data` 存在，用户权限不会丢失。

---

## 安全建议

### 1. 使用 sc 用户代替 root

日常查询、开发调试请使用 `sc` 用户，避免误操作。

### 2. 限制安全组来源 IP

如果本地 IP 固定，建议限制为该 IP：

```
安全组入站规则：
- 协议：TCP
- 端口：8006
- 来源：<你的本地固定 IP>/32
```

### 3. 使用 SSH 隧道（推荐）

```bash
# Windows PowerShell
ssh -L 8006:127.0.0.1:3306 root@<服务器 IP> -N
```

然后连接 `localhost:8006`，流量通过 SSH 加密。

### 4. 定期修改密码

```bash
docker exec -it mysql mysql -u root -pSc123456
```

```sql
-- 修改 sc 用户密码
ALTER USER 'sc'@'%' IDENTIFIED BY 'NewStrongPassword123!';
FLUSH PRIVILEGES;
```

### 5. 不用时关闭端口

在腾讯云安全组临时禁用 8006 端口规则，需要时再开启。

---

## 附录：常用管理命令

```bash
# 查看所有用户
docker exec -it mysql mysql -u root -pSc123456 -e "SELECT user, host FROM mysql.user;"

# 查看 sc 用户权限
docker exec -it mysql mysql -u root -pSc123456 -e "SHOW GRANTS FOR 'sc'@'%';"

# 删除 sc 用户
docker exec -it mysql mysql -u root -pSc123456 -e "DROP USER 'sc'@'%';"

# 查看数据库列表
docker exec -it mysql mysql -u root -pSc123456 -e "SHOW DATABASES;"

# 查看表列表
docker exec -it mysql mysql -u root -pSc123456 -e "SHOW TABLES;" fastapiadmin

# 备份数据库
docker exec mysql mysqldump -u root -pSc123456 fastapiadmin > backup.sql

# 恢复数据库
docker exec -i mysql mysql -u root -pSc123456 fastapiadmin < backup.sql
```

---

## 版本历史

| 版本 | 日期 | 说明 |
|------|------|------|
| 1.0 | 2026-04-09 | 初始版本 |
