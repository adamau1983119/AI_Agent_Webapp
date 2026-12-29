#!/usr/bin/env python3
"""Mongo Tier A (topic card attention) for ops weekly visual. JSON stdout / --out.

Does NOT change Core / fetch_ga4 EVENTS. Guest browse ids stitch to user_id when linked.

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
    load_browse_map,
    parse_ymd,
    staff_emails,
    stitch_identity,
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
        u["id"] for u in users if u.get("id") and norm_email(u.get("email")) in staff
    }
    browse_map = await load_browse_map(db)
    rows = await db.interactions.find(
        {}, {"user_id": 1, "topic_id": 1, "comment": 1, "created_at": 1}
    ).to_list(200000)

    def ident(uid: str | None) -> str | None:
        stitched = stitch_identity(uid, browse_map)
        if not stitched or stitched in staff_ids:
            return None
        return stitched

    period_opens: list[dict] = []
    prior_open_ids: set[str] = set()
    guest_period, guest_prior = set(), set()
    signed_period = set()
    for r in rows:
        if r.get("comment") not in {"topic_open", "topic_next"}:
            continue
        raw = r.get("user_id")
        uid = ident(raw)
        ts = as_utc_naive(r.get("created_at"))
        if not uid or ts is None:
            continue
        if lookback0 <= ts < t0 and r.get("comment") == "topic_open":
            prior_open_ids.add(uid)
            if isinstance(raw, str) and raw.startswith("guest_"):
                guest_prior.add(raw)
        if t0 <= ts <= t1:
            period_opens.append({**r, "user_id": uid})
            if r.get("comment") == "topic_open":
                if isinstance(raw, str) and raw.startswith("guest_"):
                    guest_period.add(raw)
                elif not str(uid).startswith("guest_"):
                    signed_period.add(uid)

    topic_open = sum(1 for r in period_opens if r.get("comment") == "topic_open")
    open_users = {r["user_id"] for r in period_opens if r.get("comment") == "topic_open"}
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

    out = {
        "schema_version": SCHEMA_VERSION,
        "period_start": start_s,
        "period_end": end_s,
        "status": "mongo_live",
        "source": "mongo_interactions",
        "topic_open": topic_open,
        "topic_open_again": again,
        "return_visitor_7d": len(open_users & prior_open_ids),
        "guest_return_7d": len(guest_period & guest_prior),
        "signed_in_open_users": len(signed_period),
        "topic_open_users": len(open_users),
        "excluded_staff_user_ids": len(staff_ids),
        "stitched_guest_links": len(browse_map),
        "topic_open_note": "Mongo interactions comment=topic_open（排除員工；guest 已 stitch 則併入 user_id）",
        "topic_open_again_note": "同身份再開不同卡＋topic_next；≠ GA4 直至對帳",
        "return_visitor_7d_note": "開卡回訪＝同一 stitch 身份本期開卡且前 7 日也曾開卡；≠ 來站回訪、≠ 客戶登入回訪",
        "source_notes": "Tier A site SoT＝Mongo full scan；GA4 事件可並列對帳，不進 Core",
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
