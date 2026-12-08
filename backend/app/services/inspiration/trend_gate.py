"""P6: Trend Gate — no 'rising search' claim without evidence."""
from __future__ import annotations

from typing import Any, Dict, Optional

from app.services.inspiration.trend_evidence import (
    has_usable_trend_evidence,
    normalize_trend_evidence,
)


def can_claim_search_rising(evidence: Optional[Dict[str, Any]]) -> bool:
    return has_usable_trend_evidence(evidence)


def apply_trend_gate(
    topic: Dict[str, Any],
    evidence: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Stamp trend fields; never invent rising copy."""
    ev = normalize_trend_evidence(evidence or topic.get("trend_evidence"))
    topic["trend_evidence"] = ev
    rising = can_claim_search_rising(ev)
    topic["is_trend_alert"] = bool(rising)
    topic["trend_claim_allowed"] = bool(rising)
    if not rising:
        # Explicit HOLD for UI / copy writers
        topic["trend_copy_mode"] = "hold_no_evidence"
    else:
        topic["trend_copy_mode"] = "rising_ok"
    return topic
