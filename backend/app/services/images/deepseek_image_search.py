"""DeepSeek image search. Falls back to caller on any failure. MD-M2 ≤150."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import httpx

from app.config import settings
from app.models.image import ImageSource

logger = logging.getLogger(__name__)

SEARCH_URL = "https://api.deepseek.com/v1/tools/search"


def _image_url(item: Dict[str, Any]) -> str:
    image = item.get("image") if isinstance(item.get("image"), dict) else {}
    for key in ("originurl", "url", "thumbnail_url"):
        val = str((image or {}).get(key) or "").strip()
        if val.startswith(("http://", "https://")):
            return val
    return ""


async def search_deepseek_images(
    query: str,
    *,
    image_url: str = "",
    limit: int = 8,
    trace_id: str = "",
) -> List[Dict[str, Any]]:
    key = getattr(settings, "DEEPSEEK_API_KEY", "") or ""
    q = (query or "").strip()
    if not key or (not q and not image_url):
        return []
    payload: Dict[str, Any] = {"count": max(1, min(int(limit), 10))}
    if image_url.startswith(("http://", "https://")):
        payload["type"] = "image_to_image"
        payload["image"] = {"url": image_url}
        if q:
            payload["query"] = q[:10000]
    else:
        payload["type"] = "text_to_image"
        payload["query"] = q[:10000]
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                SEARCH_URL,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json() if resp.content else {}
    except Exception as exc:
        logger.warning("[%s] DeepSeek image search failed: %s", trace_id, exc)
        return []
    out: List[Dict[str, Any]] = []
    for idx, item in enumerate(data.get("results") or []):
        if not isinstance(item, dict):
            continue
        url = _image_url(item)
        if not url:
            continue
        out.append(
            {
                "id": f"deepseek_{trace_id}_{idx}",
                "url": url,
                "source": ImageSource.DEEPSEEK_SEARCH.value,
                "photographer": item.get("site_name") or "",
                "photographer_url": item.get("url") or "",
                "license": "Unknown",
                "keywords": [q] if q else [],
                "title": item.get("title") or "",
                "description": item.get("snippet") or "",
            }
        )
        if len(out) >= limit:
            break
    return out


class DeepSeekImageSearchService:
    async def search_images(
        self,
        keywords: str,
        page: int = 1,
        limit: int = 20,
        trace_id: str = "",
    ) -> List[Dict[str, Any]]:
        if page > 1:
            return []
        return await search_deepseek_images(keywords, limit=limit, trace_id=trace_id)
