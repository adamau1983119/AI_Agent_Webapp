"""Match facts for featured photos. MD-M2 ≤150. Do not call translation/Flash."""
from __future__ import annotations

from typing import Any, Dict, Mapping

FEATURED_CAP = 4
PHOTO_POOL_CAP = 8
_FACT_MAX = 2000


def featured_slots(existing_count: int, cap: int = FEATURED_CAP) -> int:
    return max(0, cap - max(0, int(existing_count)))


def pool_slots(existing_count: int, cap: int = PHOTO_POOL_CAP) -> int:
    return max(0, cap - max(0, int(existing_count)))


def match_fact_text(topic: Mapping[str, Any]) -> str:
    """Priority: original → content_clean → original_title → summary_flash → title."""
    sources = topic.get("sources") or []
    if isinstance(sources, list) and sources and isinstance(sources[0], dict):
        orig = str(sources[0].get("original_content") or "").strip()
        if orig:
            return orig[:_FACT_MAX]
        clean = str(sources[0].get("content_clean") or "").strip()
        if clean:
            return clean[:_FACT_MAX]
    top_clean = str(topic.get("content_clean") or "").strip()
    if top_clean:
        return top_clean[:_FACT_MAX]
    original_title = str(topic.get("original_title") or "").strip()
    if original_title:
        return original_title[:_FACT_MAX]
    flash = str(topic.get("summary_flash") or "").strip()
    if flash:
        return flash[:_FACT_MAX]
    title = str(topic.get("title") or "").strip()
    return title[:_FACT_MAX]


def topic_gallery_urls(topic: Dict[str, Any]) -> list:
    from app.services.images.source_photo_clean import unique_photo_urls

    urls = topic.get("preview_images") or []
    if isinstance(urls, list):
        return unique_photo_urls(urls, cap=FEATURED_CAP)
    return []
