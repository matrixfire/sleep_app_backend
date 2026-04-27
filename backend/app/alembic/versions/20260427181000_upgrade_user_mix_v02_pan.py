"""upgrade user mix v02 add pan

Revision ID: 20260427181000
Revises: 20260427173500
Create Date: 2026-04-27
"""

from alembic import op
import sqlalchemy as sa


revision = "20260427181000"
down_revision = "20260427173500"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "user_mix_item",
        sa.Column(
            "pan",
            sa.SmallInteger(),
            nullable=False,
            server_default="0",
            comment="声道平衡 -100(左) ~ 100(右), 0居中",
        ),
    )
    op.create_check_constraint(
        "ck_user_mix_item_pan_range",
        "user_mix_item",
        "pan >= -100 AND pan <= 100",
    )
    op.alter_column("user_mix_item", "pan", server_default=None)


def downgrade() -> None:
    op.drop_constraint("ck_user_mix_item_pan_range", "user_mix_item", type_="check")
    op.drop_column("user_mix_item", "pan")
