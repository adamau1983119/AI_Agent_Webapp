"""One-shot weekly ops pipeline (counts -> GA4 -> Ads -> upsert -> Sheet -> visuals).

Designed to be run unattended every Monday (09:00 HKT). Safety rules baked in:

* Period is ALWAYS the previous COMPLETE HKT Mon-Sun week (never a partial week).
* Refuses to re-upsert a week that already has `{start}_week_upsert.json`
  unless `--force` is given (iron rule: no duplicate upsert).
* Traffic light is CARRIED OVER from the previous week; the CEO can override
  afterwards with a single re-upsert.

Usage:
  python scripts/marketing_period_weekly_run.py                # auto period
  python scripts/marketing_period_weekly_run.py --dry-run      # print plan only
  python scripts/marketing_period_weekly_run.py --force        # re-run a week
  python scripts/marketing_period_weekly_run.py --skip-sheet   # skip Sheet push

opsOnly: no product code / i18n / pricing / generate_content changes.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "docs" / "evidence" / "marketing"
SCRIPTS = ROOT / "scripts"
PY = sys.executable


# --------------------------------------------------------------------------- #
# env + period
# --------------------------------------------------------------------------- #
def load_env() -> None:
    from dotenv import load_dotenv

    load_dotenv(ROOT / "backend" / ".env", override=False)


def previous_complete_week(today: datetime.date) -> tuple[str, str]:
    """HKT Mon-Sun: the last fully finished Mon..Sun window before `today`."""
    last_sunday = today - datetime.timedelta(days=today.weekday() + 1)  # Mon=0
    monday = last_sunday - datetime.timedelta(days=6)
    return monday.isoformat(), last_sunday.isoformat()


def valid_weeks() -> list[str]:
    out = []
    for p in sorted(EV.glob("*_week_upsert.json")):
        s = p.name.split("_")[0]
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
            sd = datetime.date.fromisoformat(s)
            ed = datetime.date.fromisoformat(doc.get("period_end") or "")
        except (ValueError, json.JSONDecodeError):
            continue
        if sd.weekday() == 0 and ed.weekday() == 6 and (ed - sd).days == 6:
            out.append(s)
    return sorted(out)


# --------------------------------------------------------------------------- #
# run helpers
# --------------------------------------------------------------------------- #
def run(script: str, args: list[str], dry: bool = False) -> tuple[int, str]:
    """Run a script for its side effects; return (rc, tail-of-output)."""
    cmd = [PY, str(SCRIPTS / script), *args]
    print("$ " + " ".join(cmd), flush=True)
    if dry:
        return 0, "(dry-run)"
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    tail = (proc.stdout or "")[-800:] + (proc.stderr or "")[-800:]
    print(tail, flush=True)
    return proc.returncode, tail


def capture_to(script: str, args: list[str], dest: Path,
               dry: bool = False) -> int:
    """Run a script whose stdout IS the JSON artifact; write it to `dest`."""
    cmd = [PY, str(SCRIPTS / script), *args]
    print("$ " + " ".join(cmd) + f"  > {dest.name}", flush=True)
    if dry:
        return 0
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        print((proc.stdout or "")[-800:] + (proc.stderr or "")[-800:], flush=True)
        return proc.returncode
    text = (proc.stdout or "").strip()
    if not text:
        print(f"WARN: {script} produced no stdout; {dest.name} not written")
        return 1
    dest.write_text(text + "\n", encoding="utf-8")
    return 0


def load(name: str) -> dict:
    p = EV / name
    if not p.is_file():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- #
# draft assembly (with carried traffic light)
# --------------------------------------------------------------------------- #
def build_draft(start: str, end: str, prev_start: str | None) -> dict:
    counts = load(f"{start}_counts.json")
    ga4 = load(f"{start}_ga4.json")
    ads = load(f"{start}_ads.json")
    core = dict(counts.get("core") or {})
    for k in ("ga4_sign_up", "ga4_generate_post", "ga4_purchase"):
        core[k] = ga4.get(k)
    for k in ("ads_spend_hkd", "ads_clicks", "ads_impr"):
        core[k] = ads.get(k)
    core.setdefault("revenue_usd", None)

    prev_core = (load(f"{prev_start}_week_upsert.json").get("core") or {}) if prev_start else {}
    prev_core = prev_core or (load(f"{prev_start}_week_draft.json").get("core") or {})
    light = (prev_core.get("traffic_light") or "yellow")
    decisions = prev_core.get("decisions") or [
        "hold_budget_small",
        "investigate_signup_to_first_compose",
    ]

    # stop-loss gates: Ads spend over trailing 30d / 90d
    end_d = datetime.date.fromisoformat(end)
    def spend_within(days: int) -> float:
        tot = 0.0
        for w in valid_weeks():
            try:
                wd = datetime.date.fromisoformat(w)
            except ValueError:
                continue
            if 0 <= (end_d - wd).days <= days:
                tot += float(load(f"{w}_ads.json").get("ads_spend_hkd") or 0)
        tot += float(ads.get("ads_spend_hkd") or 0)
        return round(tot, 2)

    new = core.get("external_new_users") or 0
    s30, s90 = spend_within(30), spend_within(90)
    core.update({
        "traffic_light": light,
        "decisions": decisions,
        "founder_noise": prev_core.get("founder_noise") or "medium",
        "stop_review_flags": {
            "review_30d": bool(s30 >= 200 and new == 0),
            "reassess_90d": bool(s90 >= 600 and 0 <= new <= 3),
            "note": f"trailing30d_ads_hkd={s30}; trailing90d_ads_hkd={s90}; new={new}",
        },
    })

    draft = {
        "schema_version": 1,
        "period_type": "week",
        "period_start": start,
        "period_end": end,
        "env": "production",
        "provisional": False,
        "core": core,
        "focus": {
            "theme": prev_core.get("focus_theme") or "hygiene",
            "metrics": {},
            "notes": f"light carried over from {prev_start or 'default'} = {light}; "
                     f"window {start}→{end} (HKT Mon-Sun)",
        },
        "segments": {},
        "source_notes": "; ".join(
            x for x in (counts.get("source_notes"), ga4.get("source_notes"),
                        ads.get("source_notes")) if x
        ),
    }
    (EV / f"{start}_week_assembled.json").write_text(
        json.dumps({**draft, "core": {k: v for k, v in core.items()
                                      if k not in ("traffic_light", "decisions",
                                                   "founder_noise", "stop_review_flags")}},
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EV / f"{start}_week_draft.json").write_text(
        json.dumps(draft, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return draft


def rebuild_sheet_csv() -> list[str]:
    """Keep only validated Mon-Sun weeks in ops_weekly.csv / .tsv."""
    src = EV / "ops_weekly_all.csv"
    if not src.is_file():
        return []
    rows = list(csv.reader(src.open(encoding="utf-8-sig", newline="")))
    header, body = rows[0], rows[1:]
    keep = set(valid_weeks())
    kept = sorted([r for r in body if r[0] in keep], key=lambda r: r[0])
    with (EV / "ops_weekly.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(kept)
    with (EV / "ops_weekly.tsv").open("w", encoding="utf-8", newline="") as f:
        f.write("\t".join(header) + "\n")
        for r in kept:
            f.write("\t".join(r) + "\n")
    return [r[0] for r in kept]


# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(description="Weekly ops pipeline (Monday run)")
    ap.add_argument("--period-start")
    ap.add_argument("--period-end")
    ap.add_argument("--force", action="store_true", help="re-run even if upsert exists")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-sheet", action="store_true")
    args = ap.parse_args()

    load_env()
    today = datetime.date.today()
    if args.period_start and args.period_end:
        start, end = args.period_start, args.period_end
    else:
        start, end = previous_complete_week(today)

    weeks = valid_weeks()
    prev_start = None
    for w in weeks:
        if w < start:
            prev_start = w
    if prev_start is None and weeks:
        prev_start = weeks[-1]

    if (EV / f"{start}_week_upsert.json").is_file() and not args.force:
        print(json.dumps({
            "skipped": True,
            "reason": f"{start} already upserted; use --force to re-run",
            "period": [start, end],
        }, ensure_ascii=False))
        return 2

    print(json.dumps({"period": [start, end], "prev": prev_start,
                      "dry_run": args.dry_run}, ensure_ascii=False), flush=True)

    fetch = [
        ("marketing_period_counts.py", ["--period-start", start, "--period-end", end],
         EV / f"{start}_counts.json"),
        ("marketing_period_fetch_ga4.py", ["--period-start", start, "--period-end", end],
         EV / f"{start}_ga4.json"),
        ("marketing_period_fetch_ga4_traffic.py",
         ["--period-start", start, "--period-end", end,
          "--out", str(EV / f"{start}_ga4_traffic.json")], None),
        ("marketing_period_fetch_ads.py", ["--period-start", start, "--period-end", end],
         EV / f"{start}_ads.json"),
        ("marketing_period_funnel_signup_compose.py",
         ["--period-start", start, "--period-end", end],
         EV / f"{start}_funnel.json"),
        ("marketing_period_fetch_tier_a.py",
         ["--period-start", start, "--period-end", end,
          "--out", str(EV / f"{start}_tier_a.json")], None),
        ("marketing_period_signed_in.py",
         ["--period-start", start, "--period-end", end,
          "--out", str(EV / f"{start}_signed_in.json")], None),
    ]
    for script, sargs, dest in fetch:
        rc = (capture_to(script, sargs, dest, args.dry_run) if dest
              else run(script, sargs, args.dry_run)[0])
        if rc != 0:
            print(f"STEP FAILED: {script} rc={rc}")
            return rc

    if args.dry_run:
        print("dry-run: skipping draft/upsert/visuals")
        return 0

    draft = build_draft(start, end, prev_start)
    up = EV / f"{start}_week_upsert.json"
    rc = capture_to("marketing_period_upsert.py",
                    ["--env", "production", "--file", str(EV / f"{start}_week_draft.json")],
                    up)
    if rc != 0:
        return rc
    # guarantee period_end exists (dashboard week-discovery depends on it)
    saved = load(up.name)
    if not saved.get("period_end"):
        saved = {**draft, "updated_at": datetime.datetime.now().isoformat(timespec="seconds")}
        up.write_text(json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    run("marketing_period_rollup.py", ["--period-start", start, "--period-end", end])

    rc, _ = run("marketing_period_export_sheet.py",
                ["--all", "--out", str(EV / "ops_weekly_all.csv")])
    kept = rebuild_sheet_csv()
    if not args.skip_sheet:
        run("marketing_period_write_sheet.py", ["--csv", str(EV / "ops_weekly.csv")])

    run("marketing_period_render_visual.py",
        ["--period-start", start, "--period-end", end,
         "--prev-start", prev_start or start, "--prev-end", end,
         "--out", str(EV / f"ops_weekly_visual_{end}.html")])
    run("marketing_period_render_dashboard.py", [])

    core = draft["core"]
    print(json.dumps({
        "period": [start, end],
        "prev": prev_start,
        "traffic_light": core.get("traffic_light"),
        "external_new_users": core.get("external_new_users"),
        "ads_spend_hkd": core.get("ads_spend_hkd"),
        "ga4_sign_up": core.get("ga4_sign_up"),
        "email_subscribers_total": core.get("email_subscribers_total"),
        "revenue_usd": core.get("revenue_usd"),
        "stop_review_flags": core.get("stop_review_flags"),
        "weeks_in_dashboard": kept,
        "artifacts": {
            "visual_html": f"docs/evidence/marketing/ops_weekly_visual_{end}.html",
            "dashboard": "docs/evidence/marketing/ops_weekly_dashboard.html",
            "sheet_csv": "docs/evidence/marketing/ops_weekly.csv",
        },
        "sheet_url": "https://docs.google.com/spreadsheets/d/"
                     f"{os.environ.get('MARKETING_OPS_SHEET_ID', '')}/edit",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
