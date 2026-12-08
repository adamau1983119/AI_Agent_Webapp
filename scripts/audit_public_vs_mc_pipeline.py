#!/usr/bin/env python3
"""P2/P6: public TopicCollector + MC channel_collector both call shared trend modules."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {
    "public": os.path.join(
        ROOT, "backend", "app", "services", "automation", "topic_collector.py"
    ),
    "mc": os.path.join(ROOT, "backend", "app", "services", "channel_collector.py"),
}
NEEDLES = [
    "fetch_trend_evidence",
    "apply_trend_gate",
    "posting_potential_stub",
]


def main() -> int:
    ok = True
    for label, path in FILES.items():
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        for n in NEEDLES:
            if n not in text:
                print(f"  [FAIL] {label} missing {n}")
                ok = False
            else:
                print(f"  • {label}.{n}: [PASS]")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
