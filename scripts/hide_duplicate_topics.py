#!/usr/bin/env python3
"""Dry-run / hide near-duplicate public topics by original_title or source URL.

Usage:
  python scripts/hide_duplicate_topics.py --hkt-day 2026-12-03
  python scripts/hide_duplicate_topics.py --hkt-day 2026-12-03 --apply
  python scripts/hide_duplicate_topics.py --days 14

Keeps newest card per key; sets hidden=true on the rest (no delete, no LLM).
"""
from __future__ import annotations

import argparse
import asyncio
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, str(BACKEND))
os.chdir(BACKEND)
try:
    from dotenv import load_dotenv

    load_dotenv(BACKEND / ".env", override=False)
except Exception:
    pass

from app.services.content_deduplication import normalize_source_url  # noqa: E402


def _source_url(doc: Dict[str, Any]) -> str:
    sources = doc.get("sources") or []
    if sources and isinstance(sources[0], dict):
        return normalize_source_url(str(sources[0].get("url") or ""))
    return ""


def _keys(doc: Dict[str, Any]) -> List[str]:
    keys: List[str] = []
    url = _source_url(doc)
    if url:
        keys.append(f"u:{url}")
    orig = (doc.get("original_title") or "").strip().lower()
    if len(orig) >= 5:
        keys.append(f"o:{orig}")
    return keys


async def _run(
    *,
    days: int,
    hkt_day: Optional[str],
    apply: bool,
    reason: str,
) -> int:
    from app.database import get_database
    from app.services.automation.topic_day_hkt import hkt_day_utc_bounds, today_hkt_str
    from app.services.repositories.topic_repository import TopicRepository

    db = await get_database()
    day = (hkt_day or "").strip() or None
    if day:
        start_utc, end_utc = hkt_day_utc_bounds(day)
        time_clause: Dict[str, Any] = {
            "generated_at": {"$gte": start_utc, "$lte": end_utc}
        }
        scope = f"hkt_day={day}"
    else:
        cutoff = datetime.utcnow() - timedelta(days=days)
        time_clause = {"created_at": {"$gte": cutoff}}
        scope = f"days={days}"

    cursor = db.topics.find(
        {
            **time_clause,
            "hidden": {"$ne": True},
            "$or": [
                {"channel_id": {"$exists": False}},
                {"channel_id": None},
                {"channel_id": ""},
            ],
        },
        {
            "id": 1,
            "title": 1,
            "original_title": 1,
            "category": 1,
            "sources": {"$slice": 1},
            "created_at": 1,
            "generated_at": 1,
        },
    ).sort("generated_at", -1)

    docs: List[Dict[str, Any]] = []
    async for doc in cursor:
        docs.append(doc)

    groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for doc in docs:
        for key in _keys(doc):
            groups[key].append(doc)

    hide_ids: List[str] = []
    seen_hide = set()
    report: List[Tuple[str, str, str, str]] = []
    for key, members in groups.items():
        if len(members) < 2:
            continue
        ordered = sorted(
            members,
            key=lambda d: d.get("generated_at") or d.get("created_at") or datetime.min,
            reverse=True,
        )
        keep = ordered[0]
        for dup in ordered[1:]:
            tid = str(dup.get("id") or "")
            if not tid or tid in seen_hide:
                continue
            seen_hide.add(tid)
            hide_ids.append(tid)
            title = str(dup.get("title") or dup.get("original_title") or "")[:40]
            report.append((key[:48], tid, str(keep.get("id") or ""), title))

    print(f"scope={scope} scanned={len(docs)} hide_candidates={len(hide_ids)}")
    print(f"today_hkt_ref={today_hkt_str()}")
    for key, tid, keep_id, title in report[:60]:
        print(f"  hide {tid} keep={keep_id} title={title!r} key={key}")
    if len(report) > 60:
        print(f"  ... +{len(report) - 60} more")

    if not apply:
        print("dry-run only; pass --apply to hide")
        return 0
    if not hide_ids:
        return 0
    repo = TopicRepository(db=db)
    n = await repo.set_topics_hidden(hide_ids, hidden=True, reason=reason)
    print(f"hidden modified={n}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Hide duplicate topic cards")
    p.add_argument("--days", type=int, default=14)
    p.add_argument(
        "--hkt-day",
        default="",
        help="HKT YYYY-MM-DD (uses generated_at). Empty = use --days window",
    )
    p.add_argument("--apply", action="store_true")
    p.add_argument("--reason", default="dup_original_or_url")
    args = p.parse_args()
    return asyncio.run(
        _run(
            days=args.days,
            hkt_day=args.hkt_day or None,
            apply=args.apply,
            reason=args.reason,
        )
    )


if __name__ == "__main__":
    raise SystemExit(main())
