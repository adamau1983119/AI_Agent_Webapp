"""Digest 產卡摘要（永不拋出；MD-M2）。Select shop 五頻道×6＝30。"""
from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("observability.digest_topics")

# 顯示名 SoT（zh-TW；與 i18n channels.category.* 對齊）
CATEGORY_LABELS_ZH = {
    "fashion": "時尚美妝",
    "food": "健康飲食",
    "trend": "AI 科技趨勢",
    "entertainment": "亞洲娛樂",
    "finance": "環球股市",
}


async def topics_hkt_summary() -> tuple[int, int, int]:
    """(世代內今日卡數, 含舊卡今日總數, 預期每日上限)。永不拋出。"""
    pack = await topics_hkt_pack()
    return int(pack["v8"]), int(pack["all"]), int(pack["expected"])


async def topics_hkt_pack() -> dict[str, Any]:
    """今日產卡 pack（含五頻道分項）。永不拋出。"""
    expected = 30
    targets: dict[str, int] = {k: 6 for k in CATEGORY_LABELS_ZH}
    by_cat: dict[str, int] = {k: -1 for k in CATEGORY_LABELS_ZH}
    gen_today = -1
    gen_v8 = -1
    try:
        from app.services.automation.topic_day_hkt import (
            _CATEGORIES,
            category_counts,
            expected_topics_today,
            hkt_day_utc_bounds,
        )
        from app.services.repositories.topic_repository import TopicRepository
        from app.utils.topic_pipeline import list_topics_generation_filter

        try:
            expected = int(expected_topics_today())
            targets = {c: int(category_counts().get(c, 0)) for c in _CATEGORIES}
        except Exception as exc:  # noqa: BLE001
            logger.warning("expected_topics_today failed: %s", exc)

        start, end = hkt_day_utc_bounds()
        day_clause = {"generated_at": {"$gte": start, "$lte": end}}
        repo = TopicRepository()
        gen_today = await repo.count(day_clause)
        gen_f = list_topics_generation_filter(include_legacy=False)
        gen_v8 = (
            await repo.count({"$and": [day_clause, gen_f]}) if gen_f else gen_today
        )
        try:
            counted = await repo.count_hkt_today_by_category(include_legacy=False)
            by_cat = {c: int(counted.get(c, 0)) for c in _CATEGORIES}
        except Exception as exc:  # noqa: BLE001
            logger.warning("count_hkt_today_by_category failed: %s", exc)
    except Exception as exc:  # noqa: BLE001
        logger.warning("topics_hkt_pack count failed: %s", exc)
    return {
        "v8": gen_v8,
        "all": gen_today,
        "expected": expected,
        "targets": targets,
        "by_category": by_cat,
    }


def format_topics_digest_line(pack: dict[str, Any]) -> str:
    """組每日基本檢查產卡一句（含 Select shop 五頻道分項）。"""
    v8 = int(pack.get("v8", -1))
    all_n = int(pack.get("all", -1))
    expected = int(pack.get("expected", 30) or 30)
    if v8 < 0:
        return "今日產卡=查詢失敗；"
    targets = pack.get("targets") or {}
    by_cat = pack.get("by_category") or {}
    parts: list[str] = []
    for key, label in CATEGORY_LABELS_ZH.items():
        got = by_cat.get(key)
        want = int(targets.get(key, 6) or 6)
        if got is None or int(got) < 0:
            parts.append(f"{label}=?—/{want}")
        else:
            parts.append(f"{label}={int(got)}/{want}")
    cats = "；".join(parts)
    return (
        f"今日產卡(v8)={v8}/{expected}（Select shop 五頻道×各6＝{expected}；"
        f"HKT；全日含舊={all_n}）；分項：{cats}；"
    )
