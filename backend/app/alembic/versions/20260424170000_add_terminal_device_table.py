"""add terminal device table

Revision ID: 20260424170000
Revises: 20260424153000
Create Date: 2026-04-24
"""

from alembic import op
import sqlalchemy as sa


revision = "20260424170000"
down_revision = "20260424153000"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "terminal_device",
        sa.Column("user_id", sa.Integer(), nullable=False, comment="所属终端用户ID"),
        sa.Column("device_sn", sa.String(length=128), nullable=False, comment="设备序列号/MAC"),
        sa.Column("device_type", sa.String(length=64), nullable=False, comment="设备型号"),
        sa.Column(
            "status",
            sa.String(length=16),
            nullable=False,
            server_default="OFFLINE",
            comment="设备状态：ONLINE/OFFLINE",
        ),
        sa.Column("bind_time", sa.DateTime(), nullable=False, comment="绑定时间"),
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
        comment="终端设备台账表",
    )
    op.create_index(op.f("ix_terminal_device_id"), "terminal_device", ["id"], unique=False)
    op.create_index(op.f("ix_terminal_device_uuid"), "terminal_device", ["uuid"], unique=True)
    op.create_index(op.f("ix_terminal_device_status"), "terminal_device", ["status"], unique=False)
    op.create_index(
        op.f("ix_terminal_device_created_time"), "terminal_device", ["created_time"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_device_updated_time"), "terminal_device", ["updated_time"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_device_is_deleted"), "terminal_device", ["is_deleted"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_terminal_device_is_deleted"), table_name="terminal_device")
    op.drop_index(op.f("ix_terminal_device_updated_time"), table_name="terminal_device")
    op.drop_index(op.f("ix_terminal_device_created_time"), table_name="terminal_device")
    op.drop_index(op.f("ix_terminal_device_status"), table_name="terminal_device")
    op.drop_index(op.f("ix_terminal_device_uuid"), table_name="terminal_device")
    op.drop_index(op.f("ix_terminal_device_id"), table_name="terminal_device")
    op.drop_table("terminal_device")
