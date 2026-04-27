"""add user history latest table

Revision ID: 20260427173500
Revises: 20260427170500
Create Date: 2026-04-27
"""

from alembic import op
import sqlalchemy as sa


revision = "20260427173500"
down_revision = "20260427170500"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_history_latest",
        sa.Column("user_id", sa.Integer(), nullable=False, comment="用户ID"),
        sa.Column("resource_type", sa.String(length=32), nullable=False, comment="资源类型"),
        sa.Column("resource_id", sa.String(length=64), nullable=False, comment="资源ID"),
        sa.Column("resource_title", sa.String(length=255), nullable=True, comment="资源标题快照"),
        sa.Column("resource_cover_url", sa.String(length=255), nullable=True, comment="资源封面URL快照"),
        sa.Column("category_code", sa.String(length=64), nullable=True, comment="分类编码"),
        sa.Column("last_action_type", sa.String(length=16), nullable=False, comment="最后行为类型：BROWSE/PLAY"),
        sa.Column("last_action_time", sa.DateTime(), nullable=False, comment="最后行为时间"),
        sa.Column("last_play_progress", sa.Integer(), nullable=True, comment="最后播放进度（秒）"),
        sa.Column("last_play_duration", sa.Integer(), nullable=True, comment="最后播放总时长（秒）"),
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False, comment="主键ID"),
        sa.Column("uuid", sa.String(length=64), nullable=False, comment="UUID全局唯一标识"),
        sa.Column("status", sa.String(length=10), nullable=False, server_default="0", comment="状态"),
        sa.Column("description", sa.Text(), nullable=True, comment="备注/描述"),
        sa.Column("created_time", sa.DateTime(), nullable=False, comment="创建时间"),
        sa.Column("updated_time", sa.DateTime(), nullable=False, comment="更新时间"),
        sa.Column("is_deleted", sa.Integer(), nullable=False, server_default="0", comment="是否删除"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("uuid"),
        sa.UniqueConstraint(
            "user_id",
            "resource_type",
            "resource_id",
            name="uq_user_history_latest_user_type_res",
        ),
        comment="用户历史聚合快照表",
    )
    op.create_index(op.f("ix_user_history_latest_id"), "user_history_latest", ["id"], unique=False)
    op.create_index(op.f("ix_user_history_latest_uuid"), "user_history_latest", ["uuid"], unique=True)
    op.create_index(
        "ix_user_history_latest_user_action_time",
        "user_history_latest",
        ["user_id", "last_action_time"],
        unique=False,
    )
    op.create_index(
        "ix_user_history_latest_user_action_type_time",
        "user_history_latest",
        ["user_id", "last_action_type", "last_action_time"],
        unique=False,
    )
    op.create_index(
        "ix_user_history_latest_user_resource_type_time",
        "user_history_latest",
        ["user_id", "resource_type", "last_action_time"],
        unique=False,
    )
    op.create_index(
        "ix_user_history_latest_user_category_time",
        "user_history_latest",
        ["user_id", "category_code", "last_action_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_user_history_latest_created_time"),
        "user_history_latest",
        ["created_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_user_history_latest_updated_time"),
        "user_history_latest",
        ["updated_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_user_history_latest_is_deleted"),
        "user_history_latest",
        ["is_deleted"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_user_history_latest_is_deleted"), table_name="user_history_latest")
    op.drop_index(op.f("ix_user_history_latest_updated_time"), table_name="user_history_latest")
    op.drop_index(op.f("ix_user_history_latest_created_time"), table_name="user_history_latest")
    op.drop_index("ix_user_history_latest_user_category_time", table_name="user_history_latest")
    op.drop_index("ix_user_history_latest_user_resource_type_time", table_name="user_history_latest")
    op.drop_index("ix_user_history_latest_user_action_type_time", table_name="user_history_latest")
    op.drop_index("ix_user_history_latest_user_action_time", table_name="user_history_latest")
    op.drop_index(op.f("ix_user_history_latest_uuid"), table_name="user_history_latest")
    op.drop_index(op.f("ix_user_history_latest_id"), table_name="user_history_latest")
    op.drop_table("user_history_latest")
