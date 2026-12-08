"""P2: Trend evidence schema + shared read (fail → none / pending)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

TREND_STATUS_NONE = "none"
TREND_STATUS_PENDING = "pending_trends"
TREND_STATUS_OK = "ok"


def empty_trend_evidence(
    seeds: Optional[List[str]] = None,
    geo: str = "US",
    status: str = TREND_STATUS_PENDING,
) -> Dict[str, Any]:
    return {
        "status": status,
        "geo": geo,
        "seeds": list(seeds or []),
        "interest": None,
        "wow": None,
        "fetched_at": None,
        "source": None,
    }


def normalize_trend_evidence(raw: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not raw or not isinstance(raw, dict):
        return empty_trend_evidence(status=TREND_STATUS_NONE)
    status = str(raw.get("status") or TREND_STATUS_NONE)
    out = empty_trend_evidence(
        seeds=list(raw.get("seeds") or []),
        geo=str(raw.get("geo") or "US"),
        status=status,
    )
    out["interest"] = raw.get("interest")
    out["wow"] = raw.get("wow")
    out["fetched_at"] = raw.get("fetched_at")
    out["source"] = raw.get("source")
    if status == TREND_STATUS_OK and out["interest"] is None:
        out["status"] = TREND_STATUS_NONE
    return out


def has_usable_trend_evidence(ev: Optional[Dict[str, Any]]) -> bool:
    n = normalize_trend_evidence(ev)
    return n["status"] == TREND_STATUS_OK and n.get("interest") is not None


def has_inspiration_pipeline_marker(topic: Optional[Dict[str, Any]]) -> bool:
    """True iff topic was written by new collector (has trend_evidence object).
    Legacy cards lack the field → no inspiration UI / no editorial AI.
    """
    if not topic or not isinstance(topic, dict):
        return False
    return isinstance(topic.get("trend_evidence"), dict)


async def fetch_trend_evidence(
    title: str,
    category: str,
    geo: str = "US",
) -> Dict[str, Any]:
    """
    Shared reader for public TopicCollector + MC channel_collector.
    External Trends not wired yet → pending_trends (honest HOLD).
    """
    seeds = [w for w in (title or "").split()[:4] if len(w) > 1][:4]
    # Placeholder: no live Trends call in this phase (P2 design + HOLD).
    _ = (category, datetime.now(timezone.utc))
    return empty_trend_evidence(seeds=seeds or [title[:40]], geo=geo, status=TREND_STATUS_PENDING)
