#!/bin/bash

# ==========================================
# 版本回退脚本
# 用途：根据部署记录回退到指定版本
# 使用方法：
#   ./rollback.sh              - 查看部署历史
#   ./rollback.sh history      - 查看部署历史
#   ./rollback.sh restore [N]  - 回退到第 N 个版本
#
# 环境变量：
#   env=dev   - 开发环境（默认）
#   env=prod  - 生产环境
# ==========================================

set -e  # 命令失败时立即退出

WORK_DIR="$(cd "$(dirname "$0")" && pwd)"

# ========== 环境配置统一入口 ==========
# 与部署脚本保持一致，默认 dev 环境
env=${env:-dev}

# 环境配置文件名映射
if [ "$env" = "dev" ]; then
    ENV_FILE_NAME=".env.dev"
else
    ENV_FILE_NAME=".env.prod"
fi
# =====================================

RECORD_FILE="/opt/ym_backend_data/deploy_backup/deploy_records.txt"
BACKUP_DIR="/opt/ym_backend_data/mysql_rollback_backup"
ENV_FILE="${WORK_DIR}/backend/env/${ENV_FILE_NAME}"

# 从环境文件读取数据库密码（如果存在）
DB_PASSWORD="Sc123456"  # 默认密码
if [ -f "$ENV_FILE" ]; then
    DB_PASSWORD=$(grep "DATABASE_PASSWORD" "$ENV_FILE" 2>/dev/null | awk -F'=' '{gsub(/["'\'']/, "", $2); print $2}' || echo "Sc123456")
    [ -z "$DB_PASSWORD" ] && DB_PASSWORD="Sc123456"
fi

log_info() { echo -e "\033[0;32m[INFO]\033[0m $1"; }
log_warn() { echo -e "\033[1;33m[WARN]\033[0m $1"; }
log_error() { echo -e "\033[0;31m[ERROR]\033[0m $1"; }

# 检查磁盘空间
check_disk_space() {
    local required_mb="${1:-500}"  # 默认需要 500MB
    local backup_path="/opt/ym_backend_data"

    # 获取可用空间（单位 KB）
    local available_kb=$(df -k "$backup_path" 2>/dev/null | awk 'NR==2 {print $4}')
    local available_mb=$((available_kb / 1024))

    if [ "$available_mb" -lt "$required_mb" ]; then
        log_error "磁盘空间不足：可用 ${available_mb}MB，需要至少 ${required_mb}MB"
        return 1
    fi

    log_info "磁盘空间检查通过：可用 ${available_mb}MB"
    return 0
}

# 验证数据库连接
verify_database() {
    log_info "验证数据库连接..."
    if docker exec mysql mysqladmin ping -h localhost -u root -p"$DB_PASSWORD" &>/dev/null; then
        log_info "✅ 数据库连接正常"
        return 0
    else
        log_error "数据库连接失败"
        return 1
    fi
}

# 验证数据恢复完整性
verify_restore_integrity() {
    log_info "验证数据恢复完整性..."

    # 检查关键表是否存在
    local tables="alembic_version users"  # 根据需要添加更多关键表
    for table in $tables; do
        if docker exec mysql mysql -u root -p"$DB_PASSWORD" -e "USE fastapiadmin; SELECT COUNT(*) FROM $table;" &>/dev/null; then
            log_info "✅ 表 $table 验证通过"
        else
            log_error "❌ 表 $table 验证失败"
            return 1
        fi
    done

    log_info "✅ 数据完整性验证通过"
    return 0
}

# 显示部署历史
show_history() {
    # 显示当前环境
    log_info "当前环境：env=$env, 配置文件=$ENV_FILE_NAME"

    echo ""
    echo "========== 部署历史 =========="
    echo ""

    if [ ! -f "$RECORD_FILE" ]; then
        log_warn "部署记录文件不存在：$RECORD_FILE"
        log_info "请先执行部署，系统会自动创建记录"
        return 1
    fi

    if [ ! -s "$RECORD_FILE" ]; then
        log_warn "部署记录文件为空：$RECORD_FILE"
        return 1
    fi

    echo "当前部署记录："
    echo "-----------------------------------------------------------------------------------"
    printf "| %-6s | %-18s | %-10s | %-8s | %-45s |\n" "序号" "时间" "分支" "Commit" "备份文件"
    echo "-----------------------------------------------------------------------------------"

    local line_num=0
    while IFS= read -r line; do
        line_num=$((line_num + 1))
        # 解析记录：| 时间 | 分支 | Commit | 备份文件 |
        local time=$(echo "$line" | awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/, "", $2); print $2}')
        local branch=$(echo "$line" | awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/, "", $3); print $3}')
        local commit=$(echo "$line" | awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/, "", $4); print $4}')
        local backup=$(echo "$line" | awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/, "", $5); print $5}')

        printf "| %-6d | %-18s | %-10s | %-8s | %-45s |\n" "$line_num" "$time" "$branch" "$commit" "$(basename $backup)"
    done < "$RECORD_FILE"

    echo "-----------------------------------------------------------------------------------"
    echo ""
    log_info "使用方法：./rollback.sh restore [序号]"
    echo ""
}

# 恢复数据库
restore_database() {
    local backup_file="$1"
    local git_commit="$2"
    local branch="$3"

    if [ ! -f "$backup_file" ]; then
        log_error "备份文件不存在：$backup_file"
        return 1
    fi

    log_info "========== 开始恢复 =========="
    log_info "目标版本：分支=$branch, Commit=$git_commit"
    log_info "备份文件：$backup_file"
    echo ""

    # 检查 MySQL 容器是否运行
    if ! docker ps | grep -q "mysql"; then
        log_error "MySQL 容器未运行，请先启动服务"
        log_info "启动命令：docker compose up -d mysql"
        return 1
    fi

    # 验证数据库连接
    verify_database || return 1

    # 停止后端服务（防止数据写入）
    log_info "停止后端服务..."
    cd "$WORK_DIR" && docker compose stop backend || true

    # 备份当前数据库（恢复前的最后保护）
    local pre_restore_backup="${BACKUP_DIR}/pre_restore_$(date +%Y%m%d_%H%M%S).sql"
    log_warn "恢复前自动备份当前数据库到：$pre_restore_backup"

    if docker exec mysql mysqldump -u root -p"$DB_PASSWORD" \
        --single-transaction \
        --databases fastapiadmin > "$pre_restore_backup" 2>/dev/null; then
        local backup_size=$(stat -c%s "$pre_restore_backup" 2>/dev/null || echo "0")
        log_info "✅ 预备份完成：${pre_restore_backup} (${backup_size} bytes)"
    else
        log_error "预备份失败，但可继续恢复"
        rm -f "$pre_restore_backup"
        pre_restore_backup=""
    fi

    # 恢复数据库
    log_info "开始恢复数据库..."
    if docker exec -i mysql mysql -u root -p"$DB_PASSWORD" < "$backup_file"; then
        log_info "✅ 数据库恢复成功"
    else
        log_error "数据库恢复失败"
        # 尝试从预备份恢复
        if [ -n "$pre_restore_backup" ] && [ -f "$pre_restore_backup" ]; then
            log_warn "尝试从预备份恢复..."
            docker exec -i mysql mysql -u root -p"$DB_PASSWORD" < "$pre_restore_backup"
        fi
        return 1
    fi

    # 验证数据完整性
    verify_restore_integrity || {
        log_error "数据完整性验证失败"
        if [ -n "$pre_restore_backup" ] && [ -f "$pre_restore_backup" ]; then
            log_warn "尝试从预备份恢复..."
            docker exec -i mysql mysql -u root -p"$DB_PASSWORD" < "$pre_restore_backup"
        fi
        return 1
    }

    # 回退代码
    log_info "回退代码到 $commit..."
    cd "$WORK_DIR"

    # 检查 Git 回退是否成功
    if git checkout "$branch" 2>/dev/null; then
        if git reset --hard "$git_commit" 2>/dev/null; then
            log_info "✅ 代码回退成功"
        else
            log_error "代码回退失败（git reset --hard 失败）"
            log_error "回退中断，请手动执行：git reset --hard $git_commit"
            return 1
        fi
    else
        log_error "代码回退失败（git checkout 失败）"
        log_error "回退中断，请手动执行：git checkout $branch"
        return 1
    fi

    # 重启服务
    log_info "重启服务..."
    if docker compose restart; then
        log_info "✅ 服务重启成功"
    else
        log_warn "服务重启失败，请手动执行：docker compose restart"
    fi

    echo ""
    log_info "========== 回退完成 =========="
    log_info "已回退到：分支=$branch, Commit=$git_commit"
    if [ -n "$pre_restore_backup" ]; then
        log_info "预备份文件（可再次回退）：$pre_restore_backup"
    fi
    echo ""
    log_info "验证回退结果："
    log_info "  1. 查看当前版本：git log -1 --oneline"
    log_info "  2. 查看部署记录：cat $RECORD_FILE"
    log_info "  3. 访问网站测试功能"
    log_info "  4. 查看后端日志：docker compose logs -f backend"
}

# 恢复到指定行号的版本
restore_to_version() {
    local target_line="$1"

    # 显示当前环境
    log_info "当前环境：env=$env, 配置文件=$ENV_FILE_NAME"
    echo ""

    if [ ! -f "$RECORD_FILE" ]; then
        log_error "部署记录文件不存在"
        return 1
    fi

    local total_lines=$(wc -l < "$RECORD_FILE")
    if [ "$target_line" -gt "$total_lines" ] || [ "$target_line" -lt 1 ]; then
        log_error "无效的行号：$target_line (共 $total_lines 条记录)"
        return 1
    fi

    # 读取指定行的记录
    local record=$(sed -n "${target_line}p" "$RECORD_FILE")

    # 解析记录
    local deploy_time=$(echo "$record" | awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/, "", $2); print $2}')
    local branch=$(echo "$record" | awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/, "", $3); print $3}')
    local commit=$(echo "$record" | awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/, "", $4); print $4}')
    local backup_file=$(echo "$record" | awk -F'|' '{gsub(/^[ \t]+|[ \t]+$/, "", $5); print $5}')

    echo ""
    log_info "回退目标："
    log_info "  时间：$deploy_time"
    log_info "  分支：$branch"
    log_info "  Commit: $commit"
    log_info "  备份：$backup_file"
    echo ""

    # 检查备份文件是否存在
    if [ ! -f "$backup_file" ]; then
        log_error "备份文件不存在：$backup_file"
        log_error "可能已被删除或移动，无法回退"
        return 1
    fi

    read -p "确认恢复？(y/n): " -n 1 -r
    echo ""

    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_info "操作已取消"
        exit 0
    fi

    restore_database "$backup_file" "$commit" "$branch"
}

# 主函数
case "${1:-history}" in
    history|list|"")
        show_history
        ;;
    restore)
        if [ -z "$2" ]; then
            show_history
            if [ $? -eq 0 ]; then
                read -p "输入要回退的记录行号：" line
            else
                exit 1
            fi
        else
            line="$2"
        fi
        restore_to_version "$line"
        ;;
    *)
        echo "用法：$0 {history|restore [行号]}"
        echo ""
        echo "  history  - 显示部署历史"
        echo "  restore  - 回退到指定版本"
        echo ""
        echo "环境变量："
        echo "  env=dev   - 开发环境（默认）"
        echo "  env=prod  - 生产环境"
        echo ""
        echo "示例:"
        echo "  $0                    # 查看历史"
        echo "  $0 restore 2          # 回退到第 2 个版本"
        echo "  env=prod $0           # 使用生产环境配置查看历史"
        echo "  env=prod $0 restore 2 # 使用生产环境配置回退"
        ;;
esac
