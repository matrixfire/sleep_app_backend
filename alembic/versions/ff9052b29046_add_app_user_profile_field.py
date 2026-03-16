"""add app_user profile field

Revision ID: ff9052b29046
Revises: 37f05bee988f
Create Date: 2026-03-16 16:09:44.500384

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ff9052b29046'
down_revision: Union[str, None] = '37f05bee988f'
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
