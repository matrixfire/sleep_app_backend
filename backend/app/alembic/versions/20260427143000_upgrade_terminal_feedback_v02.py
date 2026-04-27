"""upgrade terminal feedback v0.2 fields and status flow

Revision ID: 20260427143000
Revises: 20260425190000
Create Date: 2026-04-27
"""

from alembic import op
import sqlalchemy as sa


revision = "20260427143000"
down_revision = "20260425190000"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "terminal_feedback",
        sa.Column(
            "feedback_type",
            sa.String(length=32),
            nullable=True,
            comment="反馈类型：PRODUCT_FUNCTION/BUG/SUGGESTION",
        ),
    )
    op.add_column(
        "terminal_feedback",
        sa.Column("app_source_path", sa.String(length=255), nullable=True, comment="APP页面来源路径"),
    )
    op.add_column(
        "terminal_feedback",
        sa.Column("device_info", sa.String(length=255), nullable=True, comment="设备与系统信息"),
    )
    op.add_column(
        "terminal_feedback",
        sa.Column("reply_content", sa.Text(), nullable=True, comment="运营回复内容"),
    )
    op.add_column(
        "terminal_feedback",
        sa.Column("replied_by", sa.Integer(), nullable=True, comment="回复人（运营用户ID）"),
    )
    op.add_column(
        "terminal_feedback",
        sa.Column("replied_time", sa.DateTime(), nullable=True, comment="回复时间"),
    )

    op.execute(
        """
        UPDATE terminal_feedback
        SET status = CASE
            WHEN status = 'PENDING' THEN 'UNREAD'
            WHEN status = 'RESOLVED' THEN 'REPLIED'
            ELSE status
        END
        """
    )
    op.alter_column(
        "terminal_feedback",
        "status",
        existing_type=sa.String(length=16),
        nullable=False,
        server_default="UNREAD",
        existing_comment="状态：PENDING/RESOLVED",
        comment="状态：UNREAD/READ/REPLIED",
    )
    op.create_index(
        op.f("ix_terminal_feedback_feedback_type"),
        "terminal_feedback",
        ["feedback_type"],
        unique=False,
    )
    op.create_index(
        op.f("ix_terminal_feedback_user_id_status"),
        "terminal_feedback",
        ["user_id", "status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_terminal_feedback_user_id_status"), table_name="terminal_feedback")
    op.drop_index(op.f("ix_terminal_feedback_feedback_type"), table_name="terminal_feedback")
    op.alter_column(
        "terminal_feedback",
        "status",
        existing_type=sa.String(length=16),
        nullable=False,
        server_default="PENDING",
        existing_comment="状态：UNREAD/READ/REPLIED",
        comment="状态：PENDING/RESOLVED",
    )
    op.execute(
        """
        UPDATE terminal_feedback
        SET status = CASE
            WHEN status = 'UNREAD' THEN 'PENDING'
            WHEN status = 'READ' THEN 'PENDING'
            WHEN status = 'REPLIED' THEN 'RESOLVED'
            ELSE status
        END
        """
    )
    op.drop_column("terminal_feedback", "replied_time")
    op.drop_column("terminal_feedback", "replied_by")
    op.drop_column("terminal_feedback", "reply_content")
    op.drop_column("terminal_feedback", "device_info")
    op.drop_column("terminal_feedback", "app_source_path")
    op.drop_column("terminal_feedback", "feedback_type")
