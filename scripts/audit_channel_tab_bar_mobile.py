#!/usr/bin/env python3
"""Audit mobile Channel tab bar: any dashboard-style tablist must be 2x3+sticky.

Scans frontend/src/**/*.tsx. Pages with role=tablist + btn-dashboard-tab-
must include grid-cols-3 and sticky (phone layout lock). Reports inventory.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "frontend/src"
TABLIST_RE = re.compile(r"""role=["']tablist["']""")
DASH_TAB_RE = re.compile(r"btn-dashboard-tab-")


def main() -> int:
    bars: list[Path] = []
    fails: list[str] = []
    for path in sorted(SRC.rglob("*.tsx")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        if not TABLIST_RE.search(text) or not DASH_TAB_RE.search(text):
            continue
        bars.append(path)
        rel = path.relative_to(ROOT)
        if "grid-cols-3" not in text:
            fails.append(f"{rel}: channel tablist missing grid-cols-3 (mobile 2x3)")
        if "sticky" not in text:
            fails.append(f"{rel}: channel tablist missing sticky (mobile freeze)")
        if "md:static" not in text and "md:flex" not in text:
            fails.append(f"{rel}: channel tablist missing md: desktop unlock")

    print("## audit_channel_tab_bar_mobile report")
    print(f"- channel_tablist_files: {len(bars)}")
    for path in bars:
        print(f"  - {path.relative_to(ROOT)}")
    if not bars:
        fails.append("no dashboard-style channel tablist found")
    if fails:
        print(f"FAIL | channel tab bar mobile | {len(fails)}")
        for item in fails:
            print(f"  - {item}")
        return 1
    print("PASS | channel tab bar mobile | sticky + grid-cols-3 on all bars")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
