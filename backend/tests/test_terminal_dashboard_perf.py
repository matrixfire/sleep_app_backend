from __future__ import annotations

import asyncio
import time
from types import SimpleNamespace

import pytest

from app.api.v1.module_ym_app_admin.user_manage.services.dashboard_stats_service import (
    TerminalDashboardStatsService,
)


@pytest.mark.anyio
async def test_admin_dashboard_uses_concurrent_fetching(monkeypatch: pytest.MonkeyPatch) -> None:
    """结构性性能守门：聚合查询应并发执行而非串行。"""

    async def _slow_scalar_with_new_session(*, db, stmt):
        await asyncio.sleep(0.05)
        return 0

    monkeypatch.setattr(
        "app.api.v1.module_ym_app_admin.user_manage.services.dashboard_stats_service."
        "TerminalDashboardStatsService._scalar_with_new_session",
        _slow_scalar_with_new_session,
    )

    fake_user = SimpleNamespace(id=9527, status="0", created_time=None, last_login=None)
    fake_db = SimpleNamespace(bind=None)

    started = time.perf_counter()
    data = await TerminalDashboardStatsService.build_admin_dashboard_for_user(
        db=fake_db, user=fake_user
    )
    elapsed = time.perf_counter() - started

    assert data["user_id"] == 9527
    # 若串行执行（13个任务 * 50ms）应约 0.65s；并发执行应显著低于该值。
    assert elapsed < 0.25, f"dashboard query appears sequential, elapsed={elapsed:.3f}s"
