from __future__ import annotations

import sys
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session", autouse=True)
def _alembic_upgrade_head() -> None:
    """
    Apply all Alembic migrations so the live test DB matches ORM models.

    Without this, adding columns to models (e.g. app_user.password_hash) breaks
    tests if `alembic upgrade head` was not run manually.
    """
    if str(_ROOT) not in sys.path:
        sys.path.insert(0, str(_ROOT))
    cfg = Config(str(_ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(_ROOT / "alembic"))
    command.upgrade(cfg, "head")
