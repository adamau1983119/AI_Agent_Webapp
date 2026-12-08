#!/usr/bin/env python3
"""Diff live www robots vs freeze baseline; exit 1 on drift."""
import os
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FREEZE = os.path.join(
    ROOT, "docs", "evidence", "freeze", "2026-12-08_pre_inspiration", "robots_www.txt"
)


def main() -> int:
    if not os.path.exists(FREEZE):
        print("[FAIL] missing freeze robots_www.txt")
        return 1
    with open(FREEZE, "r", encoding="utf-8") as f:
        baseline = f.read()
    with urllib.request.urlopen("https://www.ai-alterego.com/robots.txt", timeout=30) as r:
        live = r.read().decode("utf-8", errors="replace")
    if baseline.strip() != live.strip():
        print("[FAIL] www robots.txt drifted from freeze")
        return 1
    print("[PASS] www robots.txt matches freeze")
    # api x-robots-tag
    req = urllib.request.Request(
        "https://api.ai-alterego.com/robots.txt", method="HEAD"
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        tag = r.headers.get("X-Robots-Tag") or r.headers.get("x-robots-tag") or ""
    if "noindex" not in tag.lower():
        print(f"[FAIL] api x-robots-tag unexpected: {tag!r}")
        return 1
    print(f"[PASS] api x-robots-tag={tag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
