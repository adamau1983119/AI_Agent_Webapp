"""P1 soft selection: fashion downweight + Posting Potential weights."""
from __future__ import annotations

import re
from typing import Any, Dict, Optional

# Posting Potential（策略 §0）：40／20／20／10／10
POSTING_POTENTIAL_WEIGHTS = {
    "posting": 0.40,
    "discussion": 0.20,
    "search": 0.20,
    "tension": 0.10,
    "brand_safe": 0.10,
}

_FASHION_DOWN = re.compile(
    r"royal|royalty|monaco|fashion\s*week|couture\s*week|"
    r"王室|皇室|時裝週|haute\s*couture",
    re.I,
)
_FASHION_UP = re.compile(
    r"k-?beauty|skincare|serum|lipstick|makeup|tutorial|"
    r"美妝|護膚|彩妝|示範|教學",
    re.I,
)


def fashion_soft_multiplier(title: str, category: Optional[str] = None) -> float:
    """Soft preference only — never hard-block. Keep keys; adjust score."""
    cat = (category or "").lower()
    if cat and cat not in ("fashion", "Category.FASHION".lower()):
        if cat != "fashion":
            # accept enum value
            if "fashion" not in cat:
                return 1.0
    text = title or ""
    if _FASHION_DOWN.search(text):
        return 0.72
    if _FASHION_UP.search(text):
        return 1.08
    return 1.0


def apply_soft_selection(
    score: float,
    article: Dict[str, Any],
    category_value: str,
) -> Dict[str, Any]:
    title = str(article.get("title") or "")
    mult = fashion_soft_multiplier(title, category_value)
    adjusted = round(float(score) * mult, 4)
    return {
        "score": adjusted,
        "soft_multiplier": mult,
        "soft_reason": (
            "fashion_downweight"
            if mult < 1
            else ("fashion_boost" if mult > 1 else "none")
        ),
    }


def posting_potential_stub(
    base_score: float,
    has_trend_evidence: bool,
) -> Dict[str, Any]:
    """Heuristic stub until Trends wired; Search dim=0 without evidence."""
    posting = min(1.0, max(0.0, base_score))
    discussion = min(1.0, base_score * 0.9)
    search = 0.55 if has_trend_evidence else 0.0
    tension = 0.4
    brand_safe = 0.85
    w = POSTING_POTENTIAL_WEIGHTS
    total = (
        w["posting"] * posting
        + w["discussion"] * discussion
        + w["search"] * search
        + w["tension"] * tension
        + w["brand_safe"] * brand_safe
    )
    return {
        "weights": dict(w),
        "dims": {
            "posting": round(posting, 4),
            "discussion": round(discussion, 4),
            "search": round(search, 4),
            "tension": round(tension, 4),
            "brand_safe": round(brand_safe, 4),
        },
        "total": round(total, 4),
        "search_evidence": bool(has_trend_evidence),
    }
