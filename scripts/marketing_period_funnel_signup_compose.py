#!/usr/bin/env python3
"""Funnel: new account → verify → login → signed-in open → compose → VIP. No PII.

  python scripts/marketing_period_funnel_signup_compose.py --period-start 2026-10-20 --period-end 2026-10-26
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from marketing_period_lib import (  # noqa: E402
    GEN_ACTIONS,
    SCHEMA_VERSION,
    as_utc_naive,
    boot_backend,
    filter_external_users,
    hkt_bounds,
    load_browse_map,
    parse_ymd,
    staff_emails,
    stitch_identity,
)


def _drop_name(stages: list[tuple[str, int]]) -> str:
    worst, name = -1, "none_or_n_a"
    for i in range(1, len(stages)):
        prev, cur = stages[i - 1][1], stages[i][1]
        drop = prev - cur
        if prev and drop > worst:
            worst, name = drop, f"{stages[i - 1][0]}_to_{stages[i][0]}"
    return name if worst > 0 else "none_or_n_a"


async def _run(start_s: str, end_s: str) -> dict:
    boot_backend()
    from app.database import close_mongo_connection, connect_to_mongo, get_database

    start_d, end_d = parse_ymd(start_s), parse_ymd(end_s)
    t0, t1 = hkt_bounds(start_d, end_d)
    await connect_to_mongo()
    db = await get_database()
    staff = staff_emails()
    users = await db.users.find(
        {}, {"email": 1, "id": 1, "created_at": 1, "email_verified": 1, "role": 1}
    ).to_list(50000)
    ext = filter_external_users(users, staff)
    by_id = {u["id"]: u for u in ext if u.get("id")}
    new_ids = {
        u["id"]
        for u in ext
        if (c := as_utc_naive(u.get("created_at"))) and t0 <= c <= t1 and u.get("id")
    }
    verified = {uid for uid in new_ids if by_id[uid].get("email_verified")}
    auth_rows = await db.auth_events.find({}).to_list(200000)
    logged = {
        r["user_id"]
        for r in auth_rows
        if r.get("user_id") in new_ids
        and r.get("event") in {"login", "oauth_login"}
        and (ts := as_utc_naive(r.get("created_at")))
        and t0 <= ts <= t1
    }
    browse_map = await load_browse_map(db)
    opens = await db.interactions.find({}, {"user_id": 1, "comment": 1, "created_at": 1}).to_list(200000)
    opened = set()
    for row in opens:
        if row.get("comment") != "topic_open":
            continue
        ts = as_utc_naive(row.get("created_at"))
        uid = stitch_identity(row.get("user_id"), browse_map)
        if uid in new_ids and ts and t0 <= ts <= t1:
            opened.add(uid)
    ledger = await db.credit_ledger.find({}).to_list(100000)
    composed, purchased, valid = set(), set(), set()
    debit_ids = set()
    for g in ledger:
        uid = g.get("user_id")
        if uid not in by_id:
            continue
        ts = as_utc_naive(g.get("timestamp") or g.get("created_at"))
        if not ts or not (t0 <= ts <= t1):
            continue
        if g.get("action") in GEN_ACTIONS and (g.get("amount") or 0) < 0:
            composed.add(uid)
        if (g.get("amount") or 0) < 0:
            debit_ids.add(uid)
        if g.get("action") == "purchase" and (g.get("amount") or 0) > 0:
            purchased.add(uid)
    valid = composed & debit_ids
    vip_new = {
        uid
        for uid in new_ids
        if uid in valid or uid in purchased or by_id[uid].get("role") == "premium"
    }
    new_composed = new_ids & composed
    stages = [
        ("new", len(new_ids)),
        ("verified", len(verified)),
        ("logged_in", len(logged)),
        ("signed_in_open", len(opened)),
        ("compose", len(new_composed)),
        ("vip", len(vip_new)),
    ]
    out = {
        "schema_version": SCHEMA_VERSION,
        "period_start": start_s,
        "period_end": end_s,
        "funnel": {
            "external_total": len(ext),
            "external_new_in_period": len(new_ids),
            "new_verified": len(verified),
            "new_logged_in": len(logged),
            "new_signed_in_open": len(opened),
            "new_with_any_compose": len(new_composed),
            "new_with_compose_in_period": len(new_composed),
            "new_without_compose": len(new_ids - composed),
            "new_vip": len(vip_new),
            "external_ever_composed": len({g.get("user_id") for g in ledger if g.get("user_id") in by_id and g.get("action") in GEN_ACTIONS}),
            "median_hours_signup_to_first_compose": None,
            "auth_events_available": bool(auth_rows),
            "stages": {k: v for k, v in stages},
        },
        "breakpoint": _drop_name(stages),
        "source_notes": (
            "external only; six gates count people; login SoT=auth_events after deploy; "
            "GA4 sign_up ≠ Mongo new; unverified new accounts are not growth"
        ),
    }
    await close_mongo_connection()
    return out


def main() -> int:
    p = argparse.ArgumentParser(description="Signup→compose funnel (external, no PII)")
    p.add_argument("--period-start", required=True)
    p.add_argument("--period-end", required=True)
    args = p.parse_args()
    print(json.dumps(asyncio.run(_run(args.period_start, args.period_end)), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
