#!/usr/bin/env python3
"""Mongo Tier A (topic card attention) for ops weekly visual. JSON stdout / --out.

Does NOT change Core / fetch_ga4 EVENTS. Guest browse ids (guest_*) kept; staff excluded.

  python scripts/marketing_period_fetch_tier_a.py \\
      --period-start 2026-11-30 --period-end 2026-12-06 \\
      --out docs/evidence/marketing/2026-11-30_tier_a.json
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections import defaultdict
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from marketing_period_lib import (  # noqa: E402
    SCHEMA_VERSION,
    as_utc_naive,
    boot_backend,
    hkt_bounds,
    parse_ymd,
    staff_emails,
)


async def _tier_a(start_s: str, end_s: str) -> dict:
    boot_backend()
    from app.database import close_mongo_connection, connect_to_mongo, get_database
    from app.services.staff_identity import norm_email

    start_d, end_d = parse_ymd(start_s), parse_ymd(end_s)
    t0, t1 = hkt_bounds(start_d, end_d)
    lookback0 = t0 - timedelta(days=7)
    await connect_to_mongo()
    db = await get_database()
    staff = staff_emails()
    users = await db.users.find({}, {"email": 1, "id": 1}).to_list(50000)
    staff_ids = {
        u["id"]
        for u in users
        if u.get("id") and norm_email(u.get("email")) in staff
    }

    rows = await db.interactions.find(
        {
            "comment": {"$in": ["topic_open", "topic_next"]},
            "created_at": {"$gte": lookback0, "$lte": t1},
        },
        {"user_id": 1, "topic_id": 1, "comment": 1, "created_at": 1},
    ).to_list(200000)

    def keep(uid: str | None) -> bool:
        if not uid:
            return False
        if uid in staff_ids:
            return False
        return True

    period_opens: list[dict] = []
    prior_open_ids: set[str] = set()
    for r in rows:
        uid = r.get("user_id")
        if not keep(uid):
            continue
        ts = as_utc_naive(r.get("created_at"))
        if ts is None:
            continue
        if lookback0 <= ts < t0 and r.get("comment") == "topic_open":
            prior_open_ids.add(uid)
        if t0 <= ts <= t1:
            period_opens.append(r)

    topic_open = sum(1 for r in period_opens if r.get("comment") == "topic_open")
    open_users = {r["user_id"] for r in period_opens if r.get("comment") == "topic_open"}

    # again: same browse id opens a different topic, or topic_next in period
    by_uid_topics: dict[str, list[str]] = defaultdict(list)
    again = 0
    for r in period_opens:
        uid = r["user_id"]
        if r.get("comment") == "topic_next":
            again += 1
            continue
        if r.get("comment") != "topic_open":
            continue
        tid = r.get("topic_id") or ""
        seen = by_uid_topics[uid]
        if seen and tid and tid not in seen:
            again += 1
        if tid and tid not in seen:
            seen.append(tid)

    return_visitor_7d = len(open_users & prior_open_ids)
    out = {
        "schema_version": SCHEMA_VERSION,
        "period_start": start_s,
        "period_end": end_s,
        "status": "mongo_live",
        "source": "mongo_interactions",
        "topic_open": topic_open,
        "topic_open_again": again,
        "return_visitor_7d": return_visitor_7d,
        "topic_open_users": len(open_users),
        "excluded_staff_user_ids": len(staff_ids),
        "topic_open_note": "Mongo interactions comment=topic_open（排除員工；含訪客 guest_*）",
        "topic_open_again_note": "同 browse id 再開不同卡＋topic_next；≠ GA4 直至對帳",
        "return_visitor_7d_note": "本期有開卡且前 7 日也曾開卡的 browse／user 數（Mongo）",
        "source_notes": "Tier A site SoT＝Mongo；GA4 事件可並列對帳，不進 Core",
    }
    await close_mongo_connection()
    return out


def main() -> int:
    p = argparse.ArgumentParser(description="Fetch Mongo Tier A metrics for marketing week")
    p.add_argument("--period-start", required=True)
    p.add_argument("--period-end", required=True)
    p.add_argument("--out", help="Write JSON path (default stdout)")
    args = p.parse_args()
    doc = asyncio.run(_tier_a(args.period_start, args.period_end))
    text = json.dumps(doc, ensure_ascii=False, indent=2)
    if args.out:
        out = Path(args.out)
        if not out.is_absolute():
            out = ROOT / out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")
        print(f"wrote {out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
