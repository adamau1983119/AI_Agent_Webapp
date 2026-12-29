"""Unique source-photo identity and featured URL picking. MD-M2 ≤150."""
from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List
from urllib.parse import urlparse

SOURCE_URL_CAP = 12
PHOTO_POOL_CAP = 8
JPEG_FEATURED_CAP = 4

_SIZE_PREFIX = re.compile(r"^(l-|sm-|large-|small-|thumb-)", re.I)
_SIZE_SUFFIX = re.compile(r"[-_](sm|small|thumb|thumbnail|large|lg|md)$", re.I)
_EXT = re.compile(r"\.(jpg|jpeg|png|webp|gif)$", re.I)


def _as_url(value: Any) -> str:
    if isinstance(value, dict):
        value = value.get("url") or ""
    url = str(value or "").strip()
    return url if url.startswith(("http://", "https://")) else ""


def photo_identity(url: str) -> str:
    raw = _as_url(url) or str(url or "").strip()
    if not raw:
        return ""
    path = urlparse(raw.split("?")[0]).path.lower()
    name = path.rsplit("/", 1)[-1]
    name = _EXT.sub("", name)
    name = _SIZE_PREFIX.sub("", name)
    name = _SIZE_SUFFIX.sub("", name)
    return name or path


def _rank(url: str) -> tuple:
    name = urlparse(url.split("?")[0]).path.rsplit("/", 1)[-1].lower()
    large = 2 if name.startswith("l-") else (0 if name.startswith("sm-") else 1)
    raster = 0 if name.endswith(".webp") else 1
    return (large, raster, len(url))


def unique_photo_urls(values: Iterable[Any], cap: int = SOURCE_URL_CAP) -> List[str]:
    best: Dict[str, str] = {}
    order: List[str] = []
    for item in values or []:
        url = _as_url(item)
        key = photo_identity(url)
        if not url or not key:
            continue
        prev = best.get(key)
        if prev is None:
            best[key] = url
            order.append(key)
        elif _rank(url) > _rank(prev):
            best[key] = url
    return [best[key] for key in order][: max(0, int(cap))]


def unique_image_docs(images: Iterable[Dict[str, Any]], cap: int = PHOTO_POOL_CAP) -> List[Dict[str, Any]]:
    rows = [img for img in (images or []) if isinstance(img, dict)]
    rows = sorted(rows, key=lambda x: x.get("order", 0))
    picked: List[Dict[str, Any]] = []
    seen: Dict[str, int] = {}
    for img in rows:
        url = str(img.get("url") or "")
        key = photo_identity(url)
        if not key:
            continue
        if key in seen:
            idx = seen[key]
            if _rank(url) > _rank(str(picked[idx].get("url") or "")):
                picked[idx] = img
            continue
        if len(picked) >= max(0, int(cap)):
            continue
        seen[key] = len(picked)
        picked.append(img)
    return picked
