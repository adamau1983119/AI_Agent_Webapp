#!/usr/bin/env python3
"""Audit Select shop channel display names on live UI paths (SoT: channels.category.*)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = ROOT / "frontend/src/pages/Dashboard.tsx"
I18N = ROOT / "frontend/src/i18n/index.ts"
LIVE_GLOBS = ("frontend/src/**/*.{ts,tsx}", "backend/app/**/*.py", "scripts/*.py")
LEGACY = (
    "更多美食主題", "更多趨勢主題", "更多時尚主題", "美食與餐飲",
    "正在生成時尚趨勢", "正在生成美食推薦", "正在生成社交趨勢",
    "Generating fashion trends (0-10)", "Generating food recommendations (10-20)",
    "Generating social trends (20-30)", "More food topics", "More trend topics",
    "More fashion topics",
)
TABS = ("fashion", "food", "trend", "entertainment", "finance")
MORE_KEYS = (
    "dashboard.moreFashion", "dashboard.moreFood", "dashboard.moreTrend",
    "dashboard.moreEntertainment", "dashboard.moreFinance",
)
CANON = {
    "channels.category.fashion": "時尚美妝",
    "channels.category.food": "健康飲食",
    "channels.category.trend": "AI 科技趨勢",
    "channels.category.entertainment": "亞洲娛樂",
    "channels.category.finance": "環球股市",
}


def parse_ts_dict(content: str, var_name: str) -> dict[str, str]:
    match = re.search(rf"const\s+{var_name}(?:\s*:\s*[^=]+)?\s*=\s*\{{", content)
    if not match:
        return {}
    start, depth, end = match.end() - 1, 0, 0
    for index, char in enumerate(content[start:], start):
        depth += 1 if char == "{" else -1 if char == "}" else 0
        if char == "}" and depth == 0:
            end = index + 1
            break
    out: dict[str, str] = {}
    for line in content[start:end].splitlines():
        found = re.match(
            r"^['\"]([^'\"]+)['\"]\s*:\s*(?:'([^']*)'|\"([^\"]*)\"|`([^`]*)`),?",
            line.strip(),
        )
        if found:
            out[found.group(1)] = found.group(2) or found.group(3) or found.group(4) or ""
    return out


def check_legacy(paths: list[Path]) -> list[str]:
    fails, self_name = [], Path(__file__).name
    for path in paths:
        if path.name == self_name:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for literal in LEGACY:
            if literal in text:
                fails.append(f"{path.relative_to(ROOT)}: legacy {literal!r}")
    return fails


def check_dashboard(text: str) -> list[str]:
    fails = []
    for cat in TABS:
        if f"id: '{cat}'" not in text:
            fails.append(f"Dashboard missing tab {cat}")
        if f"btn-dashboard-more-{cat}" not in text:
            fails.append(f"Dashboard missing more {cat}")
    if "channels.category." not in text:
        fails.append("Dashboard must use channels.category.*")
    return fails


def check_i18n(zh: dict[str, str]) -> list[str]:
    fails = []
    for key in (*MORE_KEYS, *CANON):
        if key not in zh or not zh[key].strip():
            fails.append(f"i18n missing {key}")
    for key, expected in CANON.items():
        if zh.get(key) != expected:
            fails.append(f"SoT drift {key}")
    if "健康飲食" not in zh.get("dashboard.moreFood", ""):
        fails.append("moreFood not aligned")
    if "AI 科技趨勢" not in zh.get("dashboard.moreTrend", ""):
        fails.append("moreTrend not aligned")
    return fails


def main() -> int:
    files = sorted({p for g in LIVE_GLOBS for p in ROOT.glob(g) if p.is_file()})
    fails = check_legacy(files)
    fails += check_dashboard(DASHBOARD.read_text(encoding="utf-8")) if DASHBOARD.exists() else ["missing Dashboard"]
    fails += check_i18n(parse_ts_dict(I18N.read_text(encoding="utf-8"), "zhTW"))
    print("## audit_channel_display_names report")
    print(f"- live_files: {len(files)}")
    print(f"- required_tabs: {', '.join(TABS)}")
    if fails:
        print(f"FAIL | channel display names | {len(fails)}")
        for item in fails:
            print(f"  - {item}")
        return 1
    print("PASS | channel display names | SoT five names + Dashboard tabs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
