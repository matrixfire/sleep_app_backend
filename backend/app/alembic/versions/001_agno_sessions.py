"""add agno sessions table for AI module

Revision ID: 001_agno_sessions
Revises: initial_commit
Create Date: 2026-04-11

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '001_agno_sessions'
down_revision = '577e5326c297'  # 当前最新 revision
branch_labels = None
depends_on = None


def upgrade():
    # 创建 ai schema
    op.execute("CREATE DATABASE IF NOT EXISTS ai")
    op.execute("USE ai")

    # 创建 agno_sessions 表
    op.create_table(
        'agno_sessions',
        sa.Column('session_id', sa.String(255), nullable=False, comment='会话 ID'),
        sa.Column('session_type', sa.String(50), nullable=False, comment='会话类型 (AGENT/TEAM/WORKFLOW)'),
        sa.Column('agent_id', sa.String(255), nullable=True, comment='Agent ID'),
        sa.Column('team_id', sa.String(255), nullable=True, comment='Team ID'),
        sa.Column('workflow_id', sa.String(255), nullable=True, comment='Workflow ID'),
        sa.Column('user_id', sa.String(255), nullable=True, comment='用户名'),
        sa.Column('session_data', sa.JSON, nullable=True, comment='会话元数据'),
        sa.Column('agent_data', sa.JSON, nullable=True, comment='Agent 数据'),
        sa.Column('team_data', sa.JSON, nullable=True, comment='Team 配置数据'),
        sa.Column('workflow_data', sa.JSON, nullable=True, comment='Workflow 数据'),
        sa.Column('metadata', sa.JSON, nullable=True, comment='其他元数据'),
        sa.Column('runs', sa.JSON, nullable=True, comment='聊天记录'),
        sa.Column('summary', sa.JSON, nullable=True, comment='会话摘要'),
        sa.Column('created_at', sa.BigInteger(), nullable=False, comment='创建时间 (Unix 时间戳)'),
        sa.Column('updated_at', sa.BigInteger(), nullable=True, comment='更新时间 (Unix 时间戳)'),
        sa.PrimaryKeyConstraint('session_id'),
        comment='Agno AI 会话存储表'
    )

    # 创建索引
    op.create_index('idx_agno_sessions_session_type', 'agno_sessions', ['session_type'])
    op.create_index('idx_agno_sessions_user_id', 'agno_sessions', ['user_id'])
    op.create_index('idx_agno_sessions_created_at', 'agno_sessions', ['created_at'])

    # 创建 agno_schema_versions 表（Agno 内部使用）
    op.create_table(
        'agno_schema_versions',
        sa.Column('table_name', sa.String(255), nullable=False),
        sa.Column('version', sa.String(50), nullable=False),
        sa.Column('created_at', sa.String(50), nullable=False),
        sa.Column('updated_at', sa.String(50), nullable=True),
        sa.PrimaryKeyConstraint('table_name'),
        comment='Agno Schema 版本表'
    )


def downgrade():
    op.execute("USE ai")
    op.drop_index('idx_agno_sessions_created_at', table_name='agno_sessions')
    op.drop_index('idx_agno_sessions_user_id', table_name='agno_sessions')
    op.drop_index('idx_agno_sessions_session_type', table_name='agno_sessions')
    op.drop_table('agno_sessions')
    op.drop_table('agno_schema_versions')
