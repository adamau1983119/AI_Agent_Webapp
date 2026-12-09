"""Backfill editorial_analysis_i18n for HKT-today public cards.

Writes all supported_languages() at current EDITORIAL_PROMPT_VERSION
(e.g. editorial_v3). Open path is cache-only — run this after deploy / version bump.

Usage (from backend/, with production .env):
  python scripts/backfill_editorial_hkt_today.py
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "backend") not in sys.path:
    sys.path.insert(0, str(ROOT / "backend"))


async def main() -> int:
    from app.database import connect_to_mongo, close_mongo_connection
    from app.services.automation.topic_day_hkt import (
        hkt_today_topics_filter,
        today_hkt_str,
    )
    from app.services.inspiration.editorial_cache import ensure_editorial_cached
    from app.services.repositories.topic_repository import TopicRepository

    await connect_to_mongo()
    try:
        repo = TopicRepository()
        filt = hkt_today_topics_filter(include_legacy=False)
        col = await repo._get_collection()
        ids = []
        async for doc in col.find(filt, {"id": 1, "_id": 0}):
            tid = doc.get("id")
            if tid:
                ids.append(tid)
        print(f"HKT {today_hkt_str()} topics: {len(ids)}")
        ok = hold = skip = 0
        for tid in ids:
            r = await ensure_editorial_cached(tid, topic_repo=repo)
            st = r.get("status")
            if st == "ok":
                ok += 1
            elif st == "skip_legacy":
                skip += 1
            else:
                hold += 1
            print(f"  {tid}: {st} wrote={r.get('wrote')} holds={r.get('holds')}")
        print(f"done ok={ok} skip={skip} other={hold}")
        return 0
    finally:
        await close_mongo_connection()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
