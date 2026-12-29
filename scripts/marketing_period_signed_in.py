#!/usr/bin/env python3
"""Signed-in habit + VIP + customer return. No PII. JSON stdout. MD-M2 ≤150."""
from __future__ import annotations

import argparse, asyncio, json, sys
from collections import Counter
from datetime import timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from marketing_period_lib import (  # noqa: E402
    GEN_ACTIONS, SCHEMA_VERSION, as_utc_naive, boot_backend, filter_external_users,
    hkt_bounds, load_browse_map, parse_ymd, staff_emails, stitch_identity,
)
HKT = ZoneInfo("Asia/Hong_Kong")


def _in(ts, a, b) -> bool:
    return ts is not None and a <= ts <= b


async def _run(start_s: str, end_s: str) -> dict:
    boot_backend()
    from app.database import close_mongo_connection, connect_to_mongo, get_database

    t0, t1 = hkt_bounds(parse_ymd(start_s), parse_ymd(end_s))
    look7, look30, prev_end = t0 - timedelta(days=7), t0 - timedelta(days=30), t0 - timedelta(seconds=1)
    await connect_to_mongo()
    db = await get_database()
    users = await db.users.find({}, {"email": 1, "id": 1, "created_at": 1, "role": 1, "email_verified": 1, "google_id": 1, "language": 1}).to_list(50000)
    by_id = {u["id"]: u for u in filter_external_users(users, staff_emails()) if u.get("id")}
    auth_rows = await db.auth_events.find({}).to_list(200000)
    browse_map = await load_browse_map(db)
    opens = await db.interactions.find({}, {"user_id": 1, "comment": 1, "created_at": 1, "topic_id": 1}).to_list(200000)
    ledger = await db.credit_ledger.find({}).to_list(100000)
    topics = {t.get("id"): t.get("category") for t in await db.topics.find({}, {"id": 1, "category": 1}).to_list(50000)}

    def logins(a, b):
        ids, n, days, hours = set(), 0, {}, Counter()
        for r in auth_rows:
            uid, ts = r.get("user_id"), as_utc_naive(r.get("created_at"))
            if uid not in by_id or r.get("event") not in {"login", "oauth_login"} or not _in(ts, a, b):
                continue
            ids.add(uid); n += 1
            hkt = ts.replace(tzinfo=timezone.utc).astimezone(HKT)
            days.setdefault(uid, set()).add(hkt.date().isoformat()); hours[str(hkt.hour)] += 1
        return ids, n, days, hours

    login_ids, login_n, login_days, hours = logins(t0, t1)
    prior7, prior30 = logins(look7, prev_end)[0], logins(look30, prev_end)[0]
    open_ids, open_n, open_again, cats, seen = set(), 0, 0, Counter(), {}
    prior_open7, prior_open30 = set(), set()
    for r in opens:
        uid, ts = stitch_identity(r.get("user_id"), browse_map), as_utc_naive(r.get("created_at"))
        if r.get("comment") != "topic_open" or uid not in by_id or ts is None:
            continue
        if _in(ts, look7, prev_end): prior_open7.add(uid)
        if _in(ts, look30, prev_end): prior_open30.add(uid)
        if not _in(ts, t0, t1):
            continue
        open_ids.add(uid); open_n += 1
        tid, bucket = r.get("topic_id"), seen.setdefault(uid, set())
        if tid and bucket and tid not in bucket: open_again += 1
        if tid: bucket.add(tid)
        cats[str(topics.get(tid) or "unknown")] += 1
    compose_ids, debit_ids, purchase_ever = set(), set(), set()
    for g in ledger:
        uid, ts = g.get("user_id"), as_utc_naive(g.get("timestamp") or g.get("created_at"))
        if uid not in by_id:
            continue
        if g.get("action") == "purchase" and (g.get("amount") or 0) > 0:
            purchase_ever.add(uid)
        if not _in(ts, t0, t1):
            continue
        if (g.get("amount") or 0) < 0: debit_ids.add(uid)
        if g.get("action") in GEN_ACTIONS and (g.get("amount") or 0) < 0: compose_ids.add(uid)
    active, vip = login_ids | open_ids, set()
    vip = {uid for uid, u in by_id.items() if uid in purchase_ever or u.get("role") == "premium" or (uid in compose_ids and uid in debit_ids)}
    prior_a7, prior_a30 = prior7 | prior_open7, prior30 | prior_open30
    new_ids = {uid for uid, u in by_id.items() if (c := as_utc_naive(u.get("created_at"))) and t0 <= c <= t1}
    mean_days = (sum(len(v) for v in login_days.values()) / len(login_days)) if login_days else 0
    out = {
        "schema_version": SCHEMA_VERSION, "period_start": start_s, "period_end": end_s,
        "auth_events_available": bool(auth_rows),
        "signed_in": {"login_users": len(login_ids), "login_events": login_n, "mean_login_days": round(mean_days, 2),
                      "open_users": len(open_ids), "open_events": open_n, "open_again_users": open_again,
                      "compose_users": len(compose_ids), "hour_hkt": dict(sorted(hours.items(), key=lambda x: int(x[0]))),
                      "open_by_category": dict(cats)},
        "returning": {"customer_active": len(active), "customer_return_7d": len(active & prior_a7),
                      "customer_return_30d": len(active & prior_a30),
                      "customer_return_7d_rate": round(len(active & prior_a7) / len(active), 4) if active else 0},
        "vip": {"vip_stock": len(vip), "vip_login": len(vip & login_ids), "vip_open": len(vip & open_ids),
                "vip_compose": len(vip & compose_ids), "vip_return_7d": len((vip & active) & prior_a7)},
        "new_account_quality": {"new": len(new_ids), "verified": len({i for i in new_ids if by_id[i].get("email_verified")}),
                                "logged_in_7d_window": len(new_ids & login_ids),
                                "google": len({i for i in new_ids if by_id[i].get("google_id")}),
                                "language": dict(Counter(str(by_id[i].get("language") or "") for i in new_ids))},
        "source_notes": "no PII; login SoT=auth_events after deploy; no fake backfill; VIP=purchase|valid_member|premium; no IP",
    }
    await close_mongo_connection()
    return out


def main() -> int:
    p = argparse.ArgumentParser(description="Signed-in habit / VIP / return (no PII)")
    p.add_argument("--period-start", required=True); p.add_argument("--period-end", required=True); p.add_argument("--out")
    args = p.parse_args()
    text = json.dumps(asyncio.run(_run(args.period_start, args.period_end)), ensure_ascii=False, indent=2)
    if args.out:
        dest = Path(args.out); dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text + "\n", encoding="utf-8"); print(f"wrote {dest}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
