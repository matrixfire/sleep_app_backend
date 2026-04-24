"""add terminal feedback table

Revision ID: 20260424153000
Revises: 20260424143000
Create Date: 2026-04-24
"""

from alembic import op
import sqlalchemy as sa


revision = "20260424153000"
down_revision = "20260424143000"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "terminal_feedback",
        sa.Column("user_id", sa.Integer(), nullable=False, comment="终端用户ID"),
        sa.Column("content", sa.Text(), nullable=False, comment="留言正文"),
        sa.Column(
            "image_url",
            sa.String(length=255),
            nullable=True,
            comment="图片URL（可选，仅字符串）",
        ),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="PENDING", comment="状态：PENDING/RESOLVED"),
        sa.Column("resolved_by", sa.Integer(), nullable=True, comment="处理人（运营用户ID）"),
        sa.Column("resolved_time", sa.DateTime(), nullable=True, comment="处理时间"),
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False, comment="主键ID"),
        sa.Column("uuid", sa.String(length=64), nullable=False, comment="UUID全局唯一标识"),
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
        comment="终端用户留言表",
    )
    op.create_index(op.f("ix_terminal_feedback_id"), "terminal_feedback", ["id"], unique=False)
    op.create_index(op.f("ix_terminal_feedback_uuid"), "terminal_feedback", ["uuid"], unique=True)
    op.create_index(op.f("ix_terminal_feedback_status"), "terminal_feedback", ["status"], unique=False)
    op.create_index(
        op.f("ix_terminal_feedback_created_time"), "terminal_feedback", ["created_time"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_feedback_updated_time"), "terminal_feedback", ["updated_time"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_feedback_is_deleted"), "terminal_feedback", ["is_deleted"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_terminal_feedback_is_deleted"), table_name="terminal_feedback")
    op.drop_index(op.f("ix_terminal_feedback_updated_time"), table_name="terminal_feedback")
    op.drop_index(op.f("ix_terminal_feedback_created_time"), table_name="terminal_feedback")
    op.drop_index(op.f("ix_terminal_feedback_status"), table_name="terminal_feedback")
    op.drop_index(op.f("ix_terminal_feedback_uuid"), table_name="terminal_feedback")
    op.drop_index(op.f("ix_terminal_feedback_id"), table_name="terminal_feedback")
    op.drop_table("terminal_feedback")
