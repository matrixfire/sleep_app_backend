-- ========================================
-- Agno Sessions 表 - MySQL 版本
-- 用于 AI 助手模块的会话持久化
-- ========================================

-- 创建 ai schema（如果不存在）
CREATE DATABASE IF NOT EXISTS ai;
USE ai;

-- 创建 agno_sessions 表
CREATE TABLE IF NOT EXISTS agno_sessions (
    session_id VARCHAR(255) NOT NULL,
    session_type VARCHAR(50) NOT NULL,
    agent_id VARCHAR(255) DEFAULT NULL,
    team_id VARCHAR(255) DEFAULT NULL,
    workflow_id VARCHAR(255) DEFAULT NULL,
    user_id VARCHAR(255) DEFAULT NULL,
    session_data JSON DEFAULT NULL,
    agent_data JSON DEFAULT NULL,
    team_data JSON DEFAULT NULL,
    workflow_data JSON DEFAULT NULL,
    metadata JSON DEFAULT NULL,
    runs JSON DEFAULT NULL,
    summary JSON DEFAULT NULL,
    created_at BIGINT NOT NULL,
    updated_at BIGINT DEFAULT NULL,
    PRIMARY KEY (session_id),
    INDEX idx_session_type (session_type),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Agno AI 会话存储表';

-- 创建 agno_schema_versions 表（Agno 内部使用）
CREATE TABLE IF NOT EXISTS agno_schema_versions (
    table_name VARCHAR(255) NOT NULL,
    version VARCHAR(50) NOT NULL,
    created_at VARCHAR(50) NOT NULL,
    updated_at VARCHAR(50) DEFAULT NULL,
    PRIMARY KEY (table_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Agno Schema 版本表';
