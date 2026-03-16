"""add app_user profile fields

Revision ID: 37516de9ff35
Revises: ff9052b29046
Create Date: 2026-03-16 16:13:50.852269

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '37516de9ff35'
down_revision: Union[str, None] = 'ff9052b29046'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
