"""upgrade user favorite v0.2 polymorphic model

Revision ID: 20260427170500
Revises: 20260427143000
Create Date: 2026-04-27
"""

from alembic import op
import sqlalchemy as sa


revision = "20260427170500"
down_revision = "20260427143000"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "user_favorite",
        sa.Column("resource_type", sa.String(length=32), nullable=True, comment="资源类型"),
    )
    op.add_column(
        "user_favorite",
        sa.Column("resource_id", sa.String(length=64), nullable=True, comment="资源ID"),
    )
    op.add_column(
        "user_favorite",
        sa.Column("resource_title", sa.String(length=255), nullable=True, comment="资源标题快照"),
    )
    op.add_column(
        "user_favorite",
        sa.Column("resource_cover_url", sa.String(length=255), nullable=True, comment="资源封面URL快照"),
    )

    op.execute(
        """
        UPDATE user_favorite
        SET resource_type = 'SOUND',
            resource_id = CAST(sound_id AS CHAR)
        WHERE resource_type IS NULL
        """
    )

    op.alter_column("user_favorite", "resource_type", existing_type=sa.String(length=32), nullable=False)
    op.alter_column("user_favorite", "resource_id", existing_type=sa.String(length=64), nullable=False)

    op.create_index(
        "uq_user_favorite_user_type_res",
        "user_favorite",
        ["user_id", "resource_type", "resource_id"],
        unique=True,
    )
    op.create_index(
        "ix_user_favorite_user_created",
        "user_favorite",
        ["user_id", "created_time"],
        unique=False,
    )
    op.create_index(
        "ix_user_favorite_type_res",
        "user_favorite",
        ["resource_type", "resource_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_user_favorite_type_res", table_name="user_favorite")
    op.drop_index("ix_user_favorite_user_created", table_name="user_favorite")
    op.drop_index("uq_user_favorite_user_type_res", table_name="user_favorite")
    op.drop_column("user_favorite", "resource_cover_url")
    op.drop_column("user_favorite", "resource_title")
    op.drop_column("user_favorite", "resource_id")
    op.drop_column("user_favorite", "resource_type")
