"""add terminal message manage tables

Revision ID: 20260424143000
Revises: 20260421120000
Create Date: 2026-04-24
"""

from alembic import op
import sqlalchemy as sa


revision = "20260424143000"
down_revision = "20260421120000"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "terminal_message",
        sa.Column("title", sa.String(length=120), nullable=False, comment="消息标题"),
        sa.Column("content", sa.Text(), nullable=False, comment="消息正文"),
        sa.Column("message_type", sa.String(length=32), nullable=True, comment="消息类型（预留）"),
        sa.Column(
            "publish_scope",
            sa.String(length=16),
            nullable=False,
            server_default="ALL",
            comment="投放范围：ALL/USER",
        ),
        sa.Column(
            "target_user_id",
            sa.Integer(),
            nullable=True,
            comment="定向用户ID（scope=USER时必填）",
        ),
        sa.Column(
            "publish_status",
            sa.Integer(),
            nullable=False,
            server_default="0",
            comment="发布状态：0草稿 1已发布 2已下线",
        ),
        sa.Column("published_time", sa.DateTime(), nullable=True, comment="发布时间"),
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False, comment="主键ID"),
        sa.Column("uuid", sa.String(length=64), nullable=False, comment="UUID全局唯一标识"),
        sa.Column(
            "status",
            sa.String(length=10),
            nullable=False,
            server_default="0",
            comment="是否启用(0:启用 1:禁用)",
        ),
        sa.Column("description", sa.Text(), nullable=True, comment="备注/描述"),
        sa.Column("created_time", sa.DateTime(), nullable=False, comment="创建时间"),
        sa.Column("updated_time", sa.DateTime(), nullable=False, comment="更新时间"),
        sa.Column(
            "is_deleted",
            sa.Integer(),
            nullable=False,
            server_default="0",
            comment="是否删除 (0:未删除 1:已删除)",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("uuid"),
        comment="终端消息主表",
    )
    op.create_index(op.f("ix_terminal_message_id"), "terminal_message", ["id"], unique=False)
    op.create_index(op.f("ix_terminal_message_uuid"), "terminal_message", ["uuid"], unique=True)
    op.create_index(op.f("ix_terminal_message_status"), "terminal_message", ["status"], unique=False)
    op.create_index(
        op.f("ix_terminal_message_created_time"), "terminal_message", ["created_time"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_message_updated_time"), "terminal_message", ["updated_time"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_message_is_deleted"), "terminal_message", ["is_deleted"], unique=False
    )

    op.create_table(
        "terminal_message_read_log",
        sa.Column("message_id", sa.Integer(), nullable=False, comment="消息ID"),
        sa.Column("user_id", sa.Integer(), nullable=False, comment="终端用户ID"),
        sa.Column(
            "is_read", sa.Integer(), nullable=False, server_default="1", comment="是否已读：0否1是"
        ),
        sa.Column("read_time", sa.DateTime(), nullable=False, comment="已读时间"),
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False, comment="主键ID"),
        sa.Column("uuid", sa.String(length=64), nullable=False, comment="UUID全局唯一标识"),
        sa.Column(
            "status",
            sa.String(length=10),
            nullable=False,
            server_default="0",
            comment="是否启用(0:启用 1:禁用)",
        ),
        sa.Column("description", sa.Text(), nullable=True, comment="备注/描述"),
        sa.Column("created_time", sa.DateTime(), nullable=False, comment="创建时间"),
        sa.Column("updated_time", sa.DateTime(), nullable=False, comment="更新时间"),
        sa.Column(
            "is_deleted",
            sa.Integer(),
            nullable=False,
            server_default="0",
            comment="是否删除 (0:未删除 1:已删除)",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("message_id", "user_id", name="uq_terminal_message_user_read"),
        sa.UniqueConstraint("uuid"),
        comment="终端消息已读记录",
    )
    op.create_index(
        op.f("ix_terminal_message_read_log_id"), "terminal_message_read_log", ["id"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_message_read_log_uuid"),
        "terminal_message_read_log",
        ["uuid"],
        unique=True,
    )
    op.create_index(
        op.f("ix_terminal_message_read_log_status"),
        "terminal_message_read_log",
        ["status"],
        unique=False,
    )
    op.create_index(
        op.f("ix_terminal_message_read_log_created_time"),
        "terminal_message_read_log",
        ["created_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_terminal_message_read_log_updated_time"),
        "terminal_message_read_log",
        ["updated_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_terminal_message_read_log_is_deleted"),
        "terminal_message_read_log",
        ["is_deleted"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_terminal_message_read_log_is_deleted"), table_name="terminal_message_read_log")
    op.drop_index(op.f("ix_terminal_message_read_log_updated_time"), table_name="terminal_message_read_log")
    op.drop_index(op.f("ix_terminal_message_read_log_created_time"), table_name="terminal_message_read_log")
    op.drop_index(op.f("ix_terminal_message_read_log_status"), table_name="terminal_message_read_log")
    op.drop_index(op.f("ix_terminal_message_read_log_uuid"), table_name="terminal_message_read_log")
    op.drop_index(op.f("ix_terminal_message_read_log_id"), table_name="terminal_message_read_log")
    op.drop_table("terminal_message_read_log")

    op.drop_index(op.f("ix_terminal_message_is_deleted"), table_name="terminal_message")
    op.drop_index(op.f("ix_terminal_message_updated_time"), table_name="terminal_message")
    op.drop_index(op.f("ix_terminal_message_created_time"), table_name="terminal_message")
    op.drop_index(op.f("ix_terminal_message_status"), table_name="terminal_message")
    op.drop_index(op.f("ix_terminal_message_uuid"), table_name="terminal_message")
    op.drop_index(op.f("ix_terminal_message_id"), table_name="terminal_message")
    op.drop_table("terminal_message")
