"""add terminal recommendation table

Revision ID: 20260425190000
Revises: 20260424170000
Create Date: 2026-04-25
"""

from alembic import op
import sqlalchemy as sa


revision = "20260425190000"
down_revision = "20260424170000"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "terminal_recommendation",
        sa.Column("title", sa.String(length=120), nullable=False, comment="标题（必填）"),
        sa.Column("author", sa.String(length=80), nullable=False, comment="作者（必填）"),
        sa.Column("summary", sa.Text(), nullable=False, comment="简介（必填）"),
        sa.Column("remark", sa.String(length=500), nullable=True, comment="备注"),
        sa.Column(
            "background_image_url",
            sa.String(length=255),
            nullable=True,
            comment="背景图URL（仅字符串）",
        ),
        sa.Column("source_id", sa.BigInteger(), nullable=True, comment="采集数据ID（外部引用预留）"),
        sa.Column("start_date", sa.Date(), nullable=False, comment="生效开始日期"),
        sa.Column("end_date", sa.Date(), nullable=False, comment="生效结束日期"),
        sa.Column(
            "repeat_mode",
            sa.Integer(),
            nullable=False,
            server_default="1",
            comment="重复模式：1每日重复 2隔1日重复",
        ),
        sa.Column("status", sa.Integer(), nullable=False, server_default="1", comment="状态：1启用 0停用"),
        sa.Column("sort_weight", sa.Integer(), nullable=False, server_default="100", comment="排序权重"),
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
        comment="终端每日推荐管理表",
    )
    op.create_index(
        op.f("ix_terminal_recommendation_id"), "terminal_recommendation", ["id"], unique=False
    )
    op.create_index(
        op.f("ix_terminal_recommendation_uuid"), "terminal_recommendation", ["uuid"], unique=True
    )
    op.create_index(
        op.f("ix_terminal_recommendation_created_time"),
        "terminal_recommendation",
        ["created_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_terminal_recommendation_updated_time"),
        "terminal_recommendation",
        ["updated_time"],
        unique=False,
    )
    op.create_index(
        op.f("ix_terminal_recommendation_is_deleted"),
        "terminal_recommendation",
        ["is_deleted"],
        unique=False,
    )

    op.create_index(
        "idx_rec_active_window",
        "terminal_recommendation",
        ["status", "is_deleted", "start_date", "end_date", "repeat_mode"],
        unique=False,
    )
    op.create_index("idx_rec_source_id", "terminal_recommendation", ["source_id"], unique=False)
    op.create_index("idx_rec_sorting", "terminal_recommendation", ["sort_weight", "id"], unique=False)

    op.create_check_constraint(
        "chk_terminal_recommendation_date_range",
        "terminal_recommendation",
        "start_date <= end_date",
    )
    op.create_check_constraint(
        "chk_terminal_recommendation_repeat_mode",
        "terminal_recommendation",
        "repeat_mode IN (1,2)",
    )
    op.create_check_constraint(
        "chk_terminal_recommendation_status",
        "terminal_recommendation",
        "status IN (0,1)",
    )


def downgrade() -> None:
    op.drop_constraint("chk_terminal_recommendation_status", "terminal_recommendation", type_="check")
    op.drop_constraint(
        "chk_terminal_recommendation_repeat_mode", "terminal_recommendation", type_="check"
    )
    op.drop_constraint("chk_terminal_recommendation_date_range", "terminal_recommendation", type_="check")

    op.drop_index("idx_rec_sorting", table_name="terminal_recommendation")
    op.drop_index("idx_rec_source_id", table_name="terminal_recommendation")
    op.drop_index("idx_rec_active_window", table_name="terminal_recommendation")
    op.drop_index(op.f("ix_terminal_recommendation_is_deleted"), table_name="terminal_recommendation")
    op.drop_index(op.f("ix_terminal_recommendation_updated_time"), table_name="terminal_recommendation")
    op.drop_index(op.f("ix_terminal_recommendation_created_time"), table_name="terminal_recommendation")
    op.drop_index(op.f("ix_terminal_recommendation_uuid"), table_name="terminal_recommendation")
    op.drop_index(op.f("ix_terminal_recommendation_id"), table_name="terminal_recommendation")
    op.drop_table("terminal_recommendation")
