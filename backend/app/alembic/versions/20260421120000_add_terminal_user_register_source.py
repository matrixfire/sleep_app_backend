"""add register_source to terminal_user

Revision ID: 20260421120000
Revises: 80ba0c08f64d
Create Date: 2026-04-21

"""

from alembic import op
import sqlalchemy as sa


revision = "20260421120000"
down_revision = "80ba0c08f64d"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "terminal_user",
        sa.Column(
            "register_source",
            sa.String(length=32),
            nullable=True,
            comment="注册来源：miniprogram / app 等",
        ),
    )


def downgrade() -> None:
    op.drop_column("terminal_user", "register_source")
