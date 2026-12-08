#!/usr/bin/env python3
"""P3: editorial JSON must have 4 sections with lead + 3–5 bullets."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

from app.services.inspiration.editorial_schema import (  # noqa: E402
    adversarial_verify,
    parse_editorial_json,
)


def main() -> int:
    good = {
        "brand": {"title": "t", "lead": "l", "bullets": ["a", "b", "c"]},
        "search": {"title": "t", "lead": "pending", "bullets": ["a", "b", "c"]},
        "audience": {"title": "t", "lead": "l", "bullets": ["a", "b", "c", "d"]},
        "angle": {"title": "t", "lead": "l", "bullets": ["a", "b", "c"]},
    }
    parsed, reason = parse_editorial_json(json.dumps(good))
    if reason != "ok" or not parsed:
        print(f"[FAIL] parse good: {reason}")
        return 1
    ok, v = adversarial_verify(parsed, allow_search_pct=False)
    if not ok:
        print(f"[FAIL] verify good: {v}")
        return 1
    bad = dict(good)
    bad["search"] = {
        "title": "t",
        "lead": "因搜尋上升出卡",
        "bullets": ["search rising 40%", "x", "y"],
    }
    ok2, v2 = adversarial_verify({"sections": bad}, allow_search_pct=False)
    if ok2:
        print("[FAIL] should reject fake search claim")
        return 1
    print("[PASS] editorial schema + verifier")
    return 0


if __name__ == "__main__":
    sys.exit(main())
