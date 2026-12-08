#!/usr/bin/env python3
"""P4 static: sticky howto+onetap, inspiration panel, related list untouched."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DETAIL = os.path.join(ROOT, "frontend", "src", "pages", "TopicDetail.tsx")
PANEL = os.path.join(
    ROOT, "frontend", "src", "components", "features", "TopicInspirationPanel.tsx"
)


def main() -> int:
    with open(DETAIL, "r", encoding="utf-8") as f:
        detail = f.read()
    with open(PANEL, "r", encoding="utf-8") as f:
        panel = f.read()
    detail_checks = [
        ("sticky-topic-howto-onetap", "sticky shell"),
        ("lg:sticky", "sticky only lg+ (mobile/tablet scroll)"),
        ("aspect-video", "howto 16:9 aspect (not flat)"),
        ("object-contain", "howto letterbox keep ratio"),
        ("video-topic-howto", "howto video (all viewports)"),
        ("autoPlay", "howto autoplay"),
        ("muted", "howto muted (autoplay policy)"),
        ("howtoVideoRef", "howto play() fallback ref"),
        ("webkit-playsinline", "iOS playsinline attr"),
        ("OneTapPostPanel", "one-tap panel"),
        ("TopicInspirationPanel", "inspiration panel import/use"),
        ("list-topic-detail-related", "related list unchanged"),
        ("trend_evidence", "legacy gate: inspiration only if trend_evidence"),
    ]
    ok = True
    for needle, label in detail_checks:
        if needle not in detail:
            print(f"  [FAIL] missing {label}: {needle}")
            ok = False
        else:
            print(f"  • {label}: [PASS]")
    if "section-topic-inspiration" not in panel:
        print("  [FAIL] missing inspiration section testid: section-topic-inspiration")
        ok = False
    else:
        print("  • inspiration section testid: [PASS]")
    # related appears after inspiration (additive insert)
    i_insp = detail.find("TopicInspirationPanel")
    i_rel = detail.find("list-topic-detail-related")
    if i_insp < 0 or i_rel < 0 or i_rel < i_insp:
        print("  [FAIL] related must remain below inspiration insert")
        ok = False
    else:
        print("  • related below inspiration: [PASS]")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
