"""actually_add_app_user_profile_fields

Revision ID: 97f4ae6652d8
Revises: 37516de9ff35
Create Date: 2026-03-16 16:36:02.294979

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '97f4ae6652d8'
down_revision: Union[str, None] = '37516de9ff35'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "app_user",
        sa.Column("avatar_url", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "app_user",
        sa.Column("gender", sa.String(length=10), nullable=True),
    )
    op.add_column(
        "app_user",
        sa.Column("birthday", sa.Date(), nullable=True),
    )
    op.add_column(
        "app_user",
        sa.Column("constellation", sa.String(length=20), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("app_user", "constellation")
    op.drop_column("app_user", "birthday")
    op.drop_column("app_user", "gender")
    op.drop_column("app_user", "avatar_url")
