#!/bin/bash

# 设置全局变量
PROJECT_NAME="ym_backend"
WORK_DIR="$(cd "$(dirname "$0")" && pwd)"

# ========== 环境配置统一入口 ==========
# 通过环境变量控制部署环境，可选值：dev, prod
# 使用方法：env=prod ./deploy.sh start
# 未设置时默认为 prod（生产环境）
env=${env:-prod}

# 环境配置文件名映射
if [ "$env" = "dev" ]; then
    ENV_FILE=".env.dev"
else
    ENV_FILE=".env.prod"
fi
# =====================================

# 检测脚本执行位置
# 如果当前目录包含 docker-compose.yaml，说明脚本在项目内执行
if [ -f "${WORK_DIR}/docker-compose.yaml" ] || [ -f "${WORK_DIR}/docker-compose.yml" ]; then
    # 脚本在项目内执行，项目路径就是当前目录
    PROJECT_PATH="${WORK_DIR}"
else
    # 脚本在项目外执行，项目路径是子目录
    PROJECT_PATH="${WORK_DIR}/${PROJECT_NAME}"
fi

GIT_REPO="backend@43.139.227.122:/usr/maiFar/ym_backend.git"

# 日志级别控制
LOG_LEVEL=${LOG_LEVEL:-INFO}

# 打印带时间戳的日志
log() {
    local message="$1"
    local level=${2:-INFO}

    # 根据日志级别决定是否输出
    case $LOG_LEVEL in
        DEBUG) ;;
        INFO) [[ $level == "DEBUG" ]] && return ;;
        WARN) [[ $level == "DEBUG" || $level == "INFO" ]] && return ;;
        ERROR) [[ $level != "ERROR" ]] && return ;;
    esac

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [$level] $message"
}

# 检查系统依赖
check_permissions() {
    log "==========🔍 检查权限...==========" "INFO"
    # 检查脚本文件是否有执行权限
    if [ ! -x "$0" ]; then
        log "⚠️ 当前脚本没有执行权限，请使用 chmod +x $0 添加执行权限" "ERROR"
        exit 1
    else
        log "✅ 脚本已有执行权限" "INFO"
    fi

    log "==========🔍 检查系统依赖...==========" "INFO"
    local missing_deps=()

    for cmd in git docker ; do
        if ! command -v $cmd &> /dev/null; then
            missing_deps+=($cmd)
            log "❌ $cmd 未安装" "ERROR"
        else
            log "🎉 $cmd 已安装 - $($cmd --version 2>/dev/null || $cmd -v)" "INFO"
        fi
    done

    if [ ${#missing_deps[@]} -ne 0 ]; then
        log "❌ 缺少依赖: ${missing_deps[*]}" "ERROR"
        exit 1
    fi

    log "✅ 所有依赖检查通过" "INFO"
}

# 停止项目容器
stop_project() {
    log "==========⏹️ 停止项目容器...==========" "INFO"
    log "📂 当前工作目录: $(pwd)" "INFO"
    log "🎯 项目完整路径: ${PROJECT_PATH}" "INFO"
    log "🗂️  工作目录: ${WORK_DIR}" "INFO"

    if [ -d "${PROJECT_PATH}" ]; then
        log "📂 进入项目目录: ${PROJECT_PATH}" "INFO"
        cd "${PROJECT_PATH}" || { log "❌ 无法进入项目目录：${PROJECT_PATH}" "ERROR"; exit 1; }

        if [ -f "docker-compose.yaml" ] || [ -f "docker-compose.yml" ]; then
            docker compose down || { log "❌ 停止容器失败" "ERROR"; exit 1; }
            log "✅ 项目容器已停止并删除" "INFO"
        else
            log "❌ docker-compose 文件未找到" "ERROR"
            exit 1
        fi
    else
        log "📥 项目不存在，开始克隆代码到 ${PROJECT_PATH}" "INFO"
        log "📂 进入工作目录: ${WORK_DIR}" "INFO"
        cd "${WORK_DIR}" || { log "❌ 无法进入工作目录：${WORK_DIR}" "ERROR"; exit 1; }
        git clone "${GIT_REPO}" || { log "❌ 项目克隆失败：${GIT_REPO}" "ERROR"; exit 1; }
        log "📂 克隆完成，进入项目目录: ${PROJECT_PATH}" "INFO"
        cd "${PROJECT_PATH}" || { log "❌ 无法进入项目目录：${PROJECT_PATH}" "ERROR"; exit 1; }
        UPDATE_FRONTEND=true
        UPDATE_FASTAPP=true
        UPDATE_FASTDOCS=true
        log "✅ 代码克隆成功，当前目录: $(pwd)" "INFO"
    fi
}

# 更新代码
update_code() {
    log "==========🔍 更新最新代码...==========" "INFO"
    log "📂 当前工作目录: $(pwd)" "INFO"
    log "🎯 项目路径: ${PROJECT_PATH}" "INFO"

    # 确保我们在正确的目录
    if [ "$(pwd)" != "${PROJECT_PATH}" ]; then
        cd "${PROJECT_PATH}" || { log "❌ 无法进入项目目录：${PROJECT_PATH}" "ERROR"; exit 1; }
    fi

    # 检查是否是新克隆的项目
    if [ ! -d ".git" ]; then
        log "📥 初始化Git仓库..." "INFO"
        git init
        git remote add origin "${GIT_REPO}"
        git pull origin master
    else
        # 保存当前分支
        local current_branch=$(git rev-parse --abbrev-ref HEAD)
        log "📂 当前Git分支: ${current_branch}" "INFO"
        git pull --force || { log "❌ 拉取更新失败" "ERROR"; exit 1; }
        git log -1 --oneline || { log "❌ 获取提交信息失败" "ERROR"; exit 1; }
    fi

    log "✅ 代码更新成功" "INFO"
}


# 检查必需目录和文件
check_directories_and_files() {
    log "==========📁 检查目录和文件...==========" "INFO"

    local missing_dirs=()
    local missing_files=()
    local permission_denied=()

    # ========== 1. 数据持久化目录 ==========
    log "📂 检查数据持久化目录..." "INFO"

    # MySQL 数据目录
    if [ ! -d "/opt/ym_backend_data/mysql_data" ]; then
        missing_dirs+=("/opt/ym_backend_data/mysql_data (MySQL 数据目录)")
        log "  ⚠️  MySQL 数据目录不存在：/opt/ym_backend_data/mysql_data" "WARN"
    else
        log "  ✅  MySQL 数据目录存在" "INFO"
    fi

    # Redis 数据目录
    if [ ! -d "/opt/ym_backend_data/redis_data" ]; then
        missing_dirs+=("/opt/ym_backend_data/redis_data (Redis 数据目录)")
        log "  ⚠️  Redis 数据目录不存在：/opt/ym_backend_data/redis_data" "WARN"
    else
        log "  ✅  Redis 数据目录存在" "INFO"
    fi

    # Nginx 日志目录
    if [ ! -d "/opt/ym_backend_data/nginx/logs" ]; then
        missing_dirs+=("/opt/ym_backend_data/nginx/logs (Nginx 日志目录)")
        log "  ⚠️  Nginx 日志目录不存在：/opt/ym_backend_data/nginx/logs" "WARN"
    else
        log "  ✅  Nginx 日志目录存在" "INFO"
        # 检查 Nginx 日志目录权限（需要写权限）
        local nginx_log_perms=$(stat -c "%a" "/opt/ym_backend_data/nginx/logs" 2>/dev/null)
        if [[ "$nginx_log_perms" != "777" && "$nginx_log_perms" != "755" ]]; then
            permission_denied+=("/opt/ym_backend_data/nginx/logs (Nginx 日志目录权限应为 755 或 777，当前为 ${nginx_log_perms})")
            log "  ⚠️  Nginx 日志目录权限不是 755 或 777 (当前权限：${nginx_log_perms})" "WARN"
        else
            log "  ✅  Nginx 日志目录权限正确 (${nginx_log_perms})" "INFO"
        fi
    fi

    # ========== 2. 静态文件目录 ==========
    log "📂 检查静态文件目录..." "INFO"

    # 前端静态文件根目录
    if [ ! -d "/var/www/html" ]; then
        missing_dirs+=("/var/www/html (前端静态文件根目录)")
        log "  ⚠️  前端静态文件根目录不存在：/var/www/html" "WARN"
    else
        log "  ✅  前端静态文件根目录存在" "INFO"
    fi

    # 前端打包文件目录
    if [ ! -d "/var/www/html/frontend/dist" ]; then
        missing_dirs+=("/var/www/html/frontend/dist (前端打包文件目录)")
        log "  ⚠️  前端打包文件目录不存在：/var/www/html/frontend/dist" "WARN"
    else
        log "  ✅  前端打包文件目录存在" "INFO"
    fi

    # 后端静态文件目录（上传文件）
    if [ ! -d "/var/www/html/backend/static/upload" ]; then
        missing_dirs+=("/var/www/html/backend/static/upload (上传文件目录)")
        log "  ⚠️  上传文件目录不存在：/var/www/html/backend/static/upload" "WARN"
    else
        log "  ✅  上传文件目录存在" "INFO"
        # 检查上传目录权限
        local upload_perms=$(stat -c "%a" "/var/www/html/backend/static/upload" 2>/dev/null)
        if [ "$upload_perms" != "777" ]; then
            permission_denied+=("/var/www/html/backend/static/upload (上传目录权限应为 777，当前为 ${upload_perms})")
            log "  ⚠️  上传目录权限不是 777 (当前权限：${upload_perms})" "WARN"
        else
            log "  ✅  上传目录权限正确 (777)" "INFO"
        fi
    fi

    # 后端日志目录
    if [ ! -d "/opt/ym_backend_data/backend/logs" ]; then
        missing_dirs+=("/opt/ym_backend_data/backend/logs (后端日志目录)")
        log "  ⚠️  后端日志目录不存在：/opt/ym_backend_data/backend/logs" "WARN"
    else
        log "  ✅  后端日志目录存在" "INFO"
        # 检查日志目录权限
        local log_perms=$(stat -c "%a" "/opt/ym_backend_data/backend/logs" 2>/dev/null)
        if [ "$log_perms" != "777" ]; then
            permission_denied+=("/opt/ym_backend_data/backend/logs (日志目录权限应为 777，当前为 ${log_perms})")
            log "  ⚠️  日志目录权限不是 777 (当前权限：${log_perms})" "WARN"
        else
            log "  ✅  日志目录权限正确 (777)" "INFO"
        fi
    fi

    # ========== 3. SSL 证书文件 ==========
    log "🔒 检查 SSL 证书文件..." "INFO"

    SSL_CERT_DIR="/etc/letsencrypt/live/it.maifar.com"
    if [ ! -d "$SSL_CERT_DIR" ]; then
        missing_dirs+=("$SSL_CERT_DIR (SSL 证书目录)")
        log "  ⚠️  SSL 证书目录不存在：$SSL_CERT_DIR" "WARN"
    else
        log "  ✅  SSL 证书目录存在" "INFO"

        # 检查证书文件是否存在
        if [ ! -f "$SSL_CERT_DIR/fullchain.pem" ]; then
            missing_files+=("$SSL_CERT_DIR/fullchain.pem (SSL 公钥证书)")
            log "  ⚠️  SSL 公钥证书不存在" "WARN"
        else
            log "  ✅  SSL 公钥证书存在" "INFO"
        fi

        if [ ! -f "$SSL_CERT_DIR/privkey.pem" ]; then
            missing_files+=("$SSL_CERT_DIR/privkey.pem (SSL 私钥证书)")
            log "  ⚠️  SSL 私钥证书不存在" "WARN"
        else
            log "  ✅  SSL 私钥证书存在" "INFO"
        fi

        # 检查证书有效期
        if [ -f "$SSL_CERT_DIR/fullchain.pem" ]; then
            log "  📅 检查 SSL 证书有效期..." "INFO"
            local expiry_date=$(openssl x509 -in "$SSL_CERT_DIR/fullchain.pem" -noout -enddate 2>/dev/null | cut -d= -f2)
            local expiry_epoch=$(date -d "$expiry_date" +%s 2>/dev/null)
            local current_epoch=$(date +%s)
            local days_left=$(( (expiry_epoch - current_epoch) / 86400 ))

            if [ -n "$expiry_date" ]; then
                log "  证书过期时间：${expiry_date}" "INFO"
                log "  距离过期还有：${days_left} 天" "INFO"

                if [ $days_left -lt 0 ]; then
                    permission_denied+=("SSL 证书已过期 (${expiry_date})")
                    log "  ❌  SSL 证书已过期！" "ERROR"
                elif [ $days_left -lt 30 ]; then
                    permission_denied+=("SSL 证书即将过期 (剩余 ${days_left} 天)")
                    log "  ⚠️  SSL 证书即将过期 (剩余 ${days_left} 天)，建议尽快续期" "WARN"
                else
                    log "  ✅  SSL 证书有效期正常" "INFO"
                fi
            fi
        fi
    fi

    # ========== 4. Nginx 配置文件 ==========
    log "📄 检查 Nginx 配置文件..." "INFO"

    if [ ! -f "${PROJECT_PATH}/devops/nginx/nginx.conf" ]; then
        missing_files+=("${PROJECT_PATH}/devops/nginx/nginx.conf (Nginx 配置文件)")
        log "  ⚠️  Nginx 配置文件不存在" "WARN"
    else
        log "  ✅  Nginx 配置文件存在" "INFO"
    fi

    # ========== 5. 后端环境配置文件 ==========
    log "📄 检查后端环境配置文件..." "INFO"

    local env_file_path="${PROJECT_PATH}/backend/env/${ENV_FILE}"
    if [ ! -f "$env_file_path" ]; then
        missing_files+=("${env_file_path} (环境配置文件)")
        log "  ⚠️  环境配置文件不存在：${env_file_path}" "WARN"
    else
        log "  ✅  环境配置文件存在：${env_file_path}" "INFO"
    fi

    # ========== 6. Alembic 迁移目录 ==========
    log "📄 检查 Alembic 迁移目录..." "INFO"

    if [ ! -d "${PROJECT_PATH}/backend/app/alembic/versions" ]; then
        missing_dirs+=("${PROJECT_PATH}/backend/app/alembic/versions (Alembic 迁移目录)")
        log "  ⚠️  Alembic 迁移目录不存在" "WARN"
    else
        log "  ✅  Alembic 迁移目录存在" "INFO"
        # 检查是否有迁移文件
        local migration_count=$(ls -1 "${PROJECT_PATH}/backend/app/alembic/versions/"*.py 2>/dev/null | wc -l)
        if [ "$migration_count" -eq 0 ]; then
            log "  ⚠️  Alembic 迁移目录为空，首次部署需要生成初始迁移" "WARN"
        else
            log "  ✅  已有 ${migration_count} 个迁移文件" "INFO"
        fi
    fi

    # ========== 汇总检查结果 ==========
    log "" "INFO"
    log "========== 检查结果汇总 ==========" "INFO"

    if [ ${#missing_dirs[@]} -eq 0 ] && [ ${#missing_files[@]} -eq 0 ] && [ ${#permission_denied[@]} -eq 0 ]; then
        log "✅ 所有目录和文件检查通过" "INFO"
        return 0
    fi

    # 输出缺失的目录
    if [ ${#missing_dirs[@]} -gt 0 ]; then
        log "" "ERROR"
        log "❌ 缺失的目录 (${#missing_dirs[@]} 个):" "ERROR"
        for dir in "${missing_dirs[@]}"; do
            log "   - $dir" "ERROR"
        done
    fi

    # 输出缺失的文件
    if [ ${#missing_files[@]} -gt 0 ]; then
        log "" "ERROR"
        log "❌ 缺失的文件 (${#missing_files[@]} 个):" "ERROR"
        for file in "${missing_files[@]}"; do
            log "   - $file" "ERROR"
        done
    fi

    # 输出权限问题
    if [ ${#permission_denied[@]} -gt 0 ]; then
        log "" "ERROR"
        log "❌ 权限问题 (${#permission_denied[@]} 个):" "ERROR"
        for perm in "${permission_denied[@]}"; do
            log "   - $perm" "ERROR"
        done
    fi

    # 输出创建目录的命令
    if [ ${#missing_dirs[@]} -gt 0 ]; then
        log "" "INFO"
        log "========== 创建缺失目录的命令 ==========" "INFO"
        log "sudo mkdir -p /opt/ym_backend_data/mysql_data" "INFO"
        log "sudo mkdir -p /opt/ym_backend_data/redis_data" "INFO"
        log "sudo mkdir -p /opt/ym_backend_data/nginx/logs" "INFO"
        log "sudo mkdir -p /opt/ym_backend_data/backend/logs" "INFO"
        log "sudo mkdir -p /var/www/html" "INFO"
        log "sudo mkdir -p /var/www/html/frontend/dist" "INFO"
        log "sudo mkdir -p /var/www/html/backend/static/upload" "INFO"
    fi

    # 输出权限设置的命令
    if [ ${#permission_denied[@]} -gt 0 ]; then
        log "" "INFO"
        log "========== 修复权限的命令 ==========" "INFO"
        log "sudo chmod -R 777 /var/www/html/backend/static/upload" "INFO"
        log "sudo chmod -R 777 /opt/ym_backend_data/backend/logs" "INFO"
        log "sudo chmod -R 755 /opt/ym_backend_data/nginx/logs  # 或 777" "INFO"
    fi

    # 输出 SSL 证书申请/续期提示
    if [[ " ${missing_dirs[*]} " =~ "SSL" ]] || [[ " ${missing_files[*]} " =~ "SSL" ]]; then
        log "" "INFO"
        log "========== SSL 证书申请提示 ==========" "INFO"
        log "SSL 证书不存在，请使用以下命令申请：" "INFO"
        log "sudo certbot certonly --nginx -d it.maifar.com" "INFO"
    fi

    # 检查是否有 SSL 证书过期问题
    local ssl_expired=false
    for item in "${permission_denied[@]}"; do
        if [[ "$item" == *"SSL"*"过期"* ]]; then
            ssl_expired=true
            break
        fi
    done

    if [ "$ssl_expired" = true ]; then
        log "" "INFO"
        log "========== SSL 证书续期命令 ==========" "INFO"
        log "SSL 证书已过期或即将过期，请使用以下命令续期：" "INFO"
        log "" "INFO"
        log "# 方式 1: 自动续期（推荐）" "INFO"
        log "sudo certbot renew --force-renewal" "INFO"
        log "" "INFO"
        log "# 方式 2: 手动续期" "INFO"
        log "sudo certbot certonly --nginx -d it.maifar.com --force-renewal" "INFO"
        log "" "INFO"
        log "# 续期后重新加载 Nginx 配置" "INFO"
        log "docker compose restart nginx" "INFO"
        log "" "INFO"
        log "# 查看证书有效期" "INFO"
        log "openssl x509 -in /etc/letsencrypt/live/it.maifar.com/fullchain.pem -noout -dates" "INFO"
    fi

    log "========================================" "INFO"

    # 任何检查失败都中断部署
    if [ ${#missing_dirs[@]} -gt 0 ] || [ ${#missing_files[@]} -gt 0 ] || [ ${#permission_denied[@]} -gt 0 ]; then
        log "" "ERROR"
        log "❌ 检查失败，请修复上述问题后重新运行部署脚本" "ERROR"
        return 1
    fi

    return 0
}

# 检查 Alembic 迁移链
check_alembic() {
    log "==========🔍 检查 Alembic 迁移链...==========" "INFO"

    # 进入后端目录
    cd "${PROJECT_PATH}/backend" || { log "❌ 无法进入 backend 目录" "ERROR"; exit 1; }

    # 检查多头
    local heads_output=$(alembic heads 2>&1)
    local heads_count=$(echo "$heads_output" | grep -c "(head)" || true)

    if [ $heads_count -eq 0 ]; then
        log "❌ 未找到迁移头，迁移链可能已损坏" "ERROR"
        log "请检查 alembic/versions 目录是否存在迁移文件" "ERROR"
        return 1
    elif [ $heads_count -gt 1 ]; then
        log "❌ 检测到多头迁移 (${heads_count} 个头)" "ERROR"
        log "" "ERROR"
        log "========== 冲突详情 ==========" "ERROR"
        echo "$heads_output" | while read -r line; do
            if [[ "$line" == *"(head)"* ]]; then
                log "  → $line" "ERROR"
            fi
        done
        log "" "ERROR"
        log "========== 修复步骤 ==========" "INFO"
        log "1. 确认最近的提交者，由后提交的人负责修复" "INFO"
        log "2. 拉取最新代码：git pull origin main" "INFO"
        log "3. 查看冲突的头：alembic heads" "INFO"
        log "4. 删除自己生成的迁移文件：rm app/alembic/versions/xxx_xxx.py" "INFO"
        log "5. 执行已有的迁移：alembic upgrade head" "INFO"
        log "6. 重新生成迁移：alembic revision --autogenerate -m \"描述\"" "INFO"
        log "7. 提交修复：git add . && git commit && git push" "INFO"
        log "" "INFO"
        log "========== 示例 ==========" "INFO"
        log "# 假设检测到以下冲突：" "INFO"
        log "#   003_add_phone (head)  ← 开发者 A 的" "INFO"
        log "#   003_add_email (head)  ← 开发者 B 的" "INFO"
        log "" "INFO"
        log "# 开发者 B 执行修复：" "INFO"
        log "git pull origin main" "INFO"
        log "rm app/alembic/versions/003_add_email.py  # 删除自己的" "INFO"
        log "alembic upgrade head                      # 应用 A 的迁移" "INFO"
        log "alembic revision --autogenerate -m \"add email\"  # 重新生成" "INFO"
        log "git add . && git commit && git push" "INFO"
        log "========================================" "INFO"
        return 1
    fi

    # 只有一个头，检查通过
    local current_head=$(echo "$heads_output" | awk '{print $1}')
    log "✅ 迁移链检查通过 (当前头：${current_head})" "INFO"
    return 0
}

# 执行数据库迁移
run_db_migration() {
    log "==========🗄️ 执行数据库迁移...==========" "INFO"

    # 等待后端容器完全启动
    sleep 10

    # 检查后端容器是否就绪
    local max_retry=30
    local retry=0
    while [ $retry -lt $max_retry ]; do
        if docker exec backend python -c "import sys; sys.exit(0)" 2>/dev/null; then
            log "✅ 后端容器就绪" "INFO"
            break
        fi
        retry=$((retry + 1))
        sleep 2
    done

    if [ $retry -eq $max_retry ]; then
        log "❌ 后端容器未就绪，跳过数据库迁移" "ERROR"
        return 1
    fi

    # 执行 Alembic upgrade 命令（使用统一的环境变量）
    docker exec backend python main.py upgrade --env ${env:-prod}
    local migration_result=$?

    if [ $migration_result -eq 0 ]; then
        log "✅ 数据库迁移完成" "INFO"
    else
        log "⚠️ 数据库迁移失败或无需迁移" "WARN"
        # 不退出，可能是首次部署或无需迁移
    fi

    return 0
}

# 构建镜像&启动容器
start_containers() {
    log "==========🚀 构建镜像&启动容器...==========" "INFO"
    cd "${PROJECT_PATH}" || { log "❌ 无法进入项目目录：${PROJECT_PATH}" "ERROR"; exit 1; }
    docker compose build || { log "❌ 镜像构建失败" "ERROR"; exit 1; }
    log "✅  Docker镜像构建成功" "INFO"
    docker compose up -d --force-recreate || { log "❌ 容器启动失败" "ERROR"; exit 1; }
    sleep 5
    log "✅ 容器启动成功" "INFO"

    # 执行数据库迁移
#    run_db_migration || true

    log "==========🗑️ 清理72小时前的旧镜像...==========" "INFO"
    # 只清理与项目相关的镜像
    local project_images=$(docker images | grep ${PROJECT_NAME} | awk '{print $3}' | wc -l)
    if [ $project_images -gt 0 ]; then
        local before_count=$(docker images | grep ${PROJECT_NAME} | wc -l)
        # 修改: 使用更准确的过滤方式清理镜像
        docker image prune -f --filter "until=72h" --filter "label=com.docker.compose.project=${PROJECT_NAME}" >/dev/null 2>&1
        local after_count=$(docker images | grep ${PROJECT_NAME} | wc -l)
        log "✅ 旧镜像清理完成，清理了 $((before_count - after_count)) 个镜像" "INFO"
    else
        log "⚠️  没有找到项目相关镜像，跳过清理" "WARN"
    fi
}

# 显示所有完整日志的函数
show_containers_logs() {
    log "==========📋 查看所有容器日志... ==========" "INFO"
    cd "${PROJECT_PATH}" || { log "❌ 无法进入项目目录：${PROJECT_PATH}" "ERROR"; exit 1; }

    # 显示容器状态
    log "📊 当前容器状态：" "INFO"
    docker compose ps --format "table {{.Service}}\t{{.Name}}\t{{.Status}}\t{{.Ports}}"

    log "📋 后端服务日志：" "INFO"
    echo "----------------------------------------"
    docker compose logs backend
    echo "----------------------------------------"

    log "💡 实时日志查看命令：" "INFO"
    log "  - 查看所有服务实时日志：docker compose logs -f" "INFO"
    log "  - 查看单个服务实时日志：docker compose logs -f [服务名]" "INFO"
    log "  - 服务名：backend, nginx, mysql, redis" "INFO"
}

# 信号处理
handle_interrupt() {
    log "==========⚠️ 收到中断信号，正在停止部署...==========" "WARN"
    # 如果在容器启动阶段中断，尝试停止容器
    if [ -d "${PROJECT_PATH}" ]; then
        cd "${PROJECT_PATH}"
        docker compose down >/dev/null 2>&1
    fi
    exit 130
}

# 主函数
main() {
    log "==========🚀 开始部署流程==========" "INFO"
    log "📂 脚本所在目录: ${WORK_DIR}" "INFO"
    log "🎯 项目完整路径: ${PROJECT_PATH}" "INFO"

    check_permissions
    stop_project
    update_code
    check_directories_and_files || { log "❌ 目录检查失败，终止部署" "ERROR"; exit 1; }
#    check_alembic || { log "❌ Alembic 检查失败，终止部署" "ERROR"; exit 1; }
    start_containers
    show_containers_logs

    log "🎉 部署完成！以下是访问信息：
    📌 官网: https://service.fastapiadmin.com
    📌 前端: https://service.fastapiadmin.com/web
    📌 小程序: https://service.fastapiadmin.com/app
    📌 登录信息: 账号 admin，密码 123456" "SUCCESS"
}

# 设置信号处理
trap handle_interrupt INT TERM


# 解析命令行参数
# 如果没有参数，则默认执行部署流程
if [ $# -eq 0 ]; then
    main "$@"
    exit 0
fi

# 重启容器函数
restart_containers() {
    log "==========🔄 重启容器...==========" "INFO"
    cd "${PROJECT_PATH}" || { log "❌ 无法进入项目目录：${PROJECT_PATH}" "ERROR"; exit 1; }
    docker compose restart || { log "❌ 容器重启失败" "ERROR"; exit 1; }
    log "✅ 容器重启成功" "INFO"
    docker compose ps
}

# 更新代码并重启函数
update_and_restart() {
    log "==========🔄 更新代码并重启...==========" "INFO"
    update_code
    cd "${PROJECT_PATH}" || { log "❌ 无法进入项目目录：${PROJECT_PATH}" "ERROR"; exit 1; }
    docker compose restart || { log "❌ 容器重启失败" "ERROR"; exit 1; }
    log "✅ 代码更新并重启成功" "INFO"
    docker compose ps
}

while [[ $# -gt 0 ]]; do
    case $1 in
        start)
            main
            exit 0
            ;;
        stop)
            stop_project
            exit 0
            ;;
        restart)
            restart_containers
            exit 0
            ;;
        update)
            update_and_restart
            exit 0
            ;;
        logs)
            show_containers_logs
            exit 0
            ;;
        help|-h)
            echo "使用说明："
            echo "  $0 [选项]"
            echo ""
            echo "选项："
            echo "  stop       停止所有容器"
            echo "  start      启动所有容器（完整部署流程）"
            echo "  restart    重启所有容器"
            echo "  update     更新代码并重启容器（不重新构建镜像）"
            echo "  logs       查看所有容器日志"
            echo "  help|-h    显示此帮助信息"
            echo ""
            echo "默认执行完整部署流程："
            echo "  1. 检查权限"
            echo "  2. 停止现有容器"
            echo "  3. 更新代码"
            echo "  4. 启动容器"
            echo "  5. 执行数据库迁移"
            echo "  6. 显示日志"
            echo ""
            echo "日志查看命令："
            echo "  查看实时日志：docker compose logs -f [服务名]"
            echo "  服务名：backend, nginx, mysql, redis"
            exit 0
            ;;
        *)
            echo "未知参数: $1"
            exit 1
            ;;
    esac
done

main "$@"