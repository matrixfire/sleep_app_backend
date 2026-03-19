"""add app_user password_hash

Revision ID: f2631d932237
Revises: 30a241306ae8
Create Date: 2026-03-19 17:48:53.585292

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f2631d932237'
down_revision: Union[str, None] = '30a241306ae8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("app_user", sa.Column("password_hash", sa.String(255), nullable=True))


def downgrade() -> None:
    op.drop_column("app_user", "password_hash")
