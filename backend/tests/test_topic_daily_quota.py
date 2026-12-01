"""HKT 每日配額與分類缺口（防重複產卡）。"""
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.services.automation.topic_day_hkt import category_deficits

_FIVE = ("fashion", "food", "trend", "entertainment", "finance")


def _targets_six():
    return {c: 6 for c in _FIVE}


def test_category_deficits_full_quota(monkeypatch):
    monkeypatch.setattr(
        "app.services.automation.topic_day_hkt.category_counts",
        _targets_six,
    )
    current = {c: 6 for c in _FIVE}
    assert category_deficits(current) == {c: 0 for c in _FIVE}


def test_category_deficits_partial(monkeypatch):
    monkeypatch.setattr(
        "app.services.automation.topic_day_hkt.category_counts",
        _targets_six,
    )
    current = {
        "fashion": 6,
        "food": 3,
        "trend": 0,
        "entertainment": 6,
        "finance": 6,
    }
    assert category_deficits(current) == {
        "fashion": 0,
        "food": 3,
        "trend": 6,
        "entertainment": 0,
        "finance": 0,
    }


def test_category_deficits_over_quota_clamped(monkeypatch):
    monkeypatch.setattr(
        "app.services.automation.topic_day_hkt.category_counts",
        _targets_six,
    )
    current = {
        "fashion": 8,
        "food": 2,
        "trend": 6,
        "entertainment": 6,
        "finance": 6,
    }
    assert category_deficits(current) == {
        "fashion": 0,
        "food": 4,
        "trend": 0,
        "entertainment": 0,
        "finance": 0,
    }


@pytest.mark.asyncio
async def test_ensure_today_only_fills_deficits(monkeypatch):
    from app.models.topic import Category
    from app.services.automation.scheduler_monitor import SchedulerMonitor

    monkeypatch.setattr(
        "app.utils.cost_controls.scheduled_topic_collection_enabled",
        lambda: True,
    )
    monkeypatch.setattr(
        "app.services.automation.scheduler_monitor.category_deficits",
        lambda current: {"fashion": 0, "food": 0, "trend": 3, "entertainment": 0, "finance": 0},
    )

    scheduler = MagicMock()
    scheduler.trigger_manual_generation = AsyncMock(return_value=[])

    monitor = SchedulerMonitor(scheduler)
    monitor.topic_repo = MagicMock()
    monitor.topic_repo.count_hkt_today_by_category = AsyncMock(
        return_value={c: 6 for c in _FIVE} | {"trend": 3}
    )

    await monitor.ensure_today_topics()

    calls = scheduler.trigger_manual_generation.await_args_list
    assert len(calls) == 1
    assert calls[0].kwargs["category"] == Category.TREND
    assert calls[0].kwargs["count"] == 3
    assert calls[0].kwargs["respect_quota"] is True
