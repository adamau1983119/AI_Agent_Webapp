"""Render an ACCUMULATING multi-week ops dashboard (single offline HTML).

Why this exists
---------------
`marketing_period_render_visual.py` renders ONE week (a PNG/HTML snapshot).
This script renders ALL validated weeks into one self-contained HTML file with
a week selector + a cross-week trend section, so that after 8-12 weeks you can
open one file and flip through any week or look at the trend.

Week discovery is automatic: any `{monday}_week_upsert.json` whose
period_start is a Monday and period_end is Sunday (7-day window) is included.
Re-running this script every week just grows the file - no manual bookkeeping.

Usage
-----
  python scripts/marketing_period_render_dashboard.py
  python scripts/marketing_period_render_dashboard.py --out <path>
  python scripts/marketing_period_render_dashboard.py --weeks 2026-10-19,2026-10-26

opsOnly: reads evidence JSON only, writes an HTML file. No product code touched.
"""

from __future__ import annotations

import argparse
import datetime
import html
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "docs" / "evidence" / "marketing"
DEFAULT_OUT = EV / "ops_weekly_dashboard.html"

ORANGE = "#E8590C"
INK = "#1A1A1A"
MUTED = "#6B6B6B"
CANVAS = "#F4F1EC"


def _load_sibling():
    """Import marketing_period_render_visual.py as a library (reuse its layout)."""
    spec = importlib.util.spec_from_file_location(
        "mp_render_visual", ROOT / "scripts" / "marketing_period_render_visual.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mp = _load_sibling()


# --------------------------------------------------------------------------- #
# week discovery
# --------------------------------------------------------------------------- #
def validate_week(start: str, end: str) -> bool:
    """HKT Mon-Sun contract: start is Monday, end is Sunday, 7 days."""
    try:
        sd = datetime.date.fromisoformat(start)
        ed = datetime.date.fromisoformat(end)
    except (TypeError, ValueError):
        return False
    return sd.weekday() == 0 and ed.weekday() == 6 and (ed - sd).days == 6


def discover_weeks() -> list[str]:
    found: list[str] = []
    for p in sorted(EV.glob("*_week_upsert.json")):
        start = p.name.split("_")[0]
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if validate_week(start, doc.get("period_end") or ""):
            found.append(start)
    return sorted(found)


def iso_week_label(start: str, end: str) -> str:
    d = datetime.date.fromisoformat(start)
    y, w, _ = d.isocalendar()
    return f"{start} → {end}（{y}-W{w:02d}）"


# --------------------------------------------------------------------------- #
# cross-week trend charts
# --------------------------------------------------------------------------- #
def trend_svg(
    title: str,
    labels: list[str],
    values: list[float],
    unit: str = "",
    digits: int = 0,
) -> str:
    W, H = 640, 176
    pad_l, pad_r, pad_t, pad_b = 48, 16, 24, 38
    n = len(labels)
    if n == 0:
        return ""
    mx = max(values) or 1
    span_x = W - pad_l - pad_r
    span_y = H - pad_t - pad_b

    def px(i: float) -> float:
        return pad_l + span_x * (i / max(1, n - 1))

    def py(v: float) -> float:
        return pad_t + span_y * (1 - v / mx)

    pts = " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(values))
    area = f"{px(0):.1f},{pad_t + span_y:.1f} {pts} {px(n - 1):.1f},{pad_t + span_y:.1f}"
    use_bars = n <= 3  # a 2-3 point "line" reads as a triangle; bars are honest

    grid = []
    for frac, lbl in ((0.0, mx), (0.5, mx / 2), (1.0, 0)):
        gy = pad_t + span_y * frac
        txt = f"{lbl:,.{digits}f}" if digits else f"{lbl:,.0f}"
        grid.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{W - pad_r}" y2="{gy:.1f}" '
            f'stroke="#EAE5DE" stroke-width="1"/>'
            f'<text x="{pad_l - 8}" y="{gy + 4:.1f}" text-anchor="end" '
            f'font-size="10" fill="{MUTED}">{txt}</text>'
        )

    slot = span_x / n
    xs = [(pad_l + slot * (i + 0.5)) if use_bars else px(i) for i in range(n)]
    bw = min(58.0, slot * 0.46)
    base_y = pad_t + span_y

    marks: list[str] = []
    if use_bars:
        for i, v in enumerate(values):
            yv = py(v)
            marks.append(
                f'<rect x="{xs[i] - bw / 2:.1f}" y="{yv:.1f}" width="{bw:.1f}" '
                f'height="{max(0.0, base_y - yv):.1f}" rx="5" fill="{ORANGE}" '
                f'fill-opacity="0.88"/>'
            )
    else:
        marks.append(f'<polygon points="{area}" fill="{ORANGE}" fill-opacity="0.10"/>')
        marks.append(
            f'<polyline points="{pts}" fill="none" stroke="{ORANGE}" stroke-width="2.4" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
        )

    for i, v in enumerate(values):
        if not use_bars:
            marks.append(
                f'<circle cx="{xs[i]:.1f}" cy="{py(v):.1f}" r="3.6" fill="#fff" '
                f'stroke="{ORANGE}" stroke-width="2.2"/>'
            )
        if n <= 14:
            vtxt = f"{v:,.{digits}f}" if digits else f"{v:,.0f}"
            marks.append(
                f'<text x="{xs[i]:.1f}" y="{py(v) - 9:.1f}" text-anchor="middle" '
                f'font-size="10.5" font-weight="700" fill="{INK}">{vtxt}</text>'
            )
        marks.append(
            f'<text x="{xs[i]:.1f}" y="{H - pad_b + 16}" text-anchor="middle" '
            f'font-size="10" fill="{MUTED}">{labels[i][5:]}</text>'
        )

    return f"""<div class="trendcard">
  <h3>{html.escape(title)}{f' <small>{html.escape(unit)}</small>' if unit else ''}</h3>
  <svg viewBox="0 0 {W} {H}" width="100%" role="img">
    {''.join(grid)}
    {''.join(marks)}
  </svg>
</div>"""


TREND_METRICS = [
    ("External new users", "external_new_users", 0),
    ("Sessions", "sessions", 0),
    ("Engaged sessions", "engaged_sessions", 0),
    ("Ads spend", "ads_spend_hkd", 2),
    ("GA4 sign_up", "ga4_sign_up", 0),
    ("Email subscribers", "email_subscribers_total", 0),
]


def trend_section(weeks: list[dict]) -> str:
    labels = [w["start"] for w in weeks]
    cards = []
    for title, key, digits in TREND_METRICS:
        vals = []
        ok = True
        for w in weeks:
            v = w["core"].get(key)
            if key == "sessions":
                v = w["totals"].get("sessions", 0)
            if key == "engaged_sessions":
                v = w["totals"].get("engaged_sessions", 0)
            try:
                vals.append(float(v or 0))
            except (TypeError, ValueError):
                ok = False
                break
        if not ok:
            continue
        cards.append(
            trend_svg(
                title,
                labels,
                vals,
                unit="HK$" if key == "ads_spend_hkd" else "",
                digits=digits,
            )
        )

    # compact all-weeks table
    head = ["Period", "New", "Ads HK$", "Sessions", "Engaged", "sign_up", "Email", "Light"]
    rows = []
    for w in weeks:
        c = w["core"]
        rows.append(
            "<tr>"
            f"<td class='mono'>{w['start']} → {w['end']}</td>"
            f"<td>{mp.num(c.get('external_new_users'))}</td>"
            f"<td>{mp.num(w['ads'].get('ads_spend_hkd'), 2)}</td>"
            f"<td>{mp.num(w['totals'].get('sessions'))}</td>"
            f"<td>{mp.num(w['totals'].get('engaged_sessions'))}</td>"
            f"<td>{mp.num(w['ga4'].get('ga4_sign_up'))}</td>"
            f"<td>{mp.num(c.get('email_subscribers_total'))}</td>"
            f"<td><span class='pill {html.escape((c.get('traffic_light') or '—').lower())}'>"
            f"{html.escape(str(c.get('traffic_light') or '—').upper())}</span></td>"
            "</tr>"
        )

    return f"""<section class="trendwrap">
  <h2 class="sec">累積趨勢 · Accumulated trend <small>{len(weeks)} 週 · 每週靠週一 upsert 自動累加</small></h2>
  <div class="trendgrid">{''.join(cards)}</div>
  <div class="tablewrap">
    <table class="hist">
      <thead><tr>{''.join(f'<th>{h}</th>' for h in head)}</tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table>
  </div>
</section>"""


# --------------------------------------------------------------------------- #
# assembly
# --------------------------------------------------------------------------- #
def split_doc(doc: str) -> tuple[str, str]:
    style = re.search(r"<style>(.*?)</style>", doc, re.S)
    body = re.search(r"<body[^>]*>(.*?)</body>", doc, re.S)
    return (style.group(1) if style else ""), (body.group(1) if body else "")


def build(weeks: list[str]) -> str:
    data = [mp.week(w) for w in weeks]
    sections = []
    style = ""
    for i, cur in enumerate(data):
        prev = data[i - 1] if i > 0 else mp.week("0000-00-00")
        doc = mp.render(cur, prev)
        st, body = split_doc(doc)
        style = style or st
        active = " active" if i == len(data) - 1 else ""
        sections.append(
            f'<section class="weekview{active}" data-week="{cur["start"]}">{body}</section>'
        )

    latest = data[-1]
    options = "".join(
        f'<option value="{w["start"]}"{" selected" if w is latest else ""}>'
        f'{iso_week_label(w["start"], w["end"])}</option>'
        for w in data
    )

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Alter Ego Ops · Weekly Reports（累積 {len(data)} 週）</title>
<style>
{style}
  body {{ background:{CANVAS}; }}
  .toolbar {{ width:1240px; margin:20px auto 0; background:#fff; border:1px solid #EDE9E3;
              border-radius:14px; padding:12px 16px; display:flex; align-items:center;
              gap:12px; flex-wrap:wrap; }}
  .toolbar select {{ font-size:14px; padding:7px 10px; border:1px solid #DCD6CE;
                     border-radius:9px; background:#fff; color:{INK}; min-width:260px; }}
  .toolbar button {{ font-size:13px; padding:7px 12px; border:1px solid #DCD6CE;
                     background:#fff; color:{INK}; border-radius:9px; cursor:pointer; }}
  .toolbar button:hover {{ background:#FBF8F4; }}
  .toolbar .grow {{ flex:1; }}
  .toolbar .hint {{ font-size:12px; color:{MUTED}; }}
  .weekview {{ display:none; }}
  .weekview.active {{ display:block; }}
  .trendwrap {{ width:1240px; margin:0 auto 40px; background:#fff; border:1px solid #EDE9E3;
                border-radius:14px; padding:16px 18px 18px; }}
  .sec {{ margin:0 0 12px; font-size:16px; }}
  .sec small {{ font-weight:400; color:{MUTED}; font-size:12px; }}
  .trendgrid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }}
  .trendcard {{ border:1px solid #F0ECE6; border-radius:12px; padding:10px 12px 4px; }}
  .trendcard h3 {{ margin:0 0 4px; font-size:13px; }}
  .trendcard h3 small {{ font-weight:400; color:{MUTED}; }}
  .tablewrap {{ margin-top:14px; overflow-x:auto; }}
  table.hist {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
  table.hist th {{ text-align:left; padding:7px 8px; border-bottom:2px solid #EFEAE3;
                   color:{MUTED}; font-weight:700; }}
  table.hist td {{ padding:7px 8px; border-bottom:1px solid #F5F2ED; }}
  table.hist td.mono {{ font-family:"SFMono-Regular",Consolas,monospace; font-size:11.5px; }}
  .pill {{ display:inline-block; padding:2px 9px; border-radius:999px; font-size:11px;
           font-weight:800; color:#fff; }}
  .pill.green {{ background:#2E7D32; }} .pill.yellow {{ background:#E8A00C; }}
  .pill.red {{ background:#C62828; }} .pill.\\— {{ background:#8A8A8A; }}
  @media (max-width:1300px) {{
    .toolbar, .trendwrap {{ width:96%; }}
    .trendgrid {{ grid-template-columns:repeat(2,1fr); }}
  }}
  @media print {{ .toolbar {{ display:none; }} .weekview {{ display:none !important; }}
                  .weekview.active {{ display:block !important; }} }}
</style>
</head>
<body>
<div class="toolbar">
  <label for="weekpick" style="font-size:13px;font-weight:700;">週別</label>
  <select id="weekpick">{options}</select>
  <button id="prevw" type="button">← 上一週</button>
  <button id="nextw" type="button">下一週 →</button>
  <button id="printw" type="button">列印／存 PDF</button>
  <span class="grow"></span>
  <span class="hint">共 {len(data)} 週 · 鍵盤 ← → 可切換 · 每週一重跑此檔會自動累加</span>
</div>
{''.join(sections)}
{trend_section(data)}
<script>
(function () {{
  var sel = document.getElementById('weekpick');
  var views = Array.prototype.slice.call(document.querySelectorAll('.weekview'));
  function show(start) {{
    views.forEach(function (v) {{
      v.classList.toggle('active', v.getAttribute('data-week') === start);
    }});
    sel.value = start;
    window.scrollTo(0, 0);
  }}
  function step(d) {{
    var i = views.findIndex(function (v) {{ return v.classList.contains('active'); }});
    i = Math.min(views.length - 1, Math.max(0, i + d));
    show(views[i].getAttribute('data-week'));
  }}
  sel.addEventListener('change', function (e) {{ show(e.target.value); }});
  document.getElementById('prevw').addEventListener('click', function () {{ step(-1); }});
  document.getElementById('nextw').addEventListener('click', function () {{ step(1); }});
  document.getElementById('printw').addEventListener('click', function () {{ window.print(); }});
  document.addEventListener('keydown', function (e) {{
    if (e.key === 'ArrowLeft') {{ step(-1); }}
    if (e.key === 'ArrowRight') {{ step(1); }}
  }});
}})();
</script>
</body>
</html>"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Render accumulating ops weekly dashboard")
    ap.add_argument("--weeks", help="comma-separated period_start list (default: auto-discover)")
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    args = ap.parse_args()

    weeks = [w.strip() for w in args.weeks.split(",") if w.strip()] if args.weeks else discover_weeks()
    if not weeks:
        print("no validated weeks found under docs/evidence/marketing/")
        return 1

    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(weeks), encoding="utf-8")
    print(
        json.dumps(
            {
                "out": str(out),
                "weeks": len(weeks),
                "range": f"{weeks[0]} → {weeks[-1]}",
                "size_kb": round(out.stat().st_size / 1024, 1),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
