"""P3: Editorial analysis JSON schema + adversarial verifier."""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional, Tuple

SECTION_KEYS = ("brand", "search", "audience", "angle")

_FAKE_SEARCH = re.compile(
    r"(搜尋上升|search\s*(up|rising|surge)|因上升出卡|trending\s*\d+%)",
    re.I,
)


def _clean_bullets(raw: Any) -> List[str]:
    if not isinstance(raw, list):
        return []
    out = []
    for b in raw:
        s = str(b or "").strip()
        if s:
            out.append(s[:240])
    return out[:3]


def parse_editorial_json(text: str) -> Tuple[Optional[Dict[str, Any]], str]:
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        return None, f"json_error:{e}"
    if not isinstance(data, dict):
        return None, "not_object"
    sections = {}
    for key in SECTION_KEYS:
        sec = data.get(key) or data.get(key.upper())
        if not isinstance(sec, dict):
            return None, f"missing_section:{key}"
        title = str(sec.get("title") or "").strip()
        lead = str(sec.get("lead") or "").strip()
        bullets = _clean_bullets(sec.get("bullets"))
        if not title or not lead or len(bullets) < 3:
            return None, f"weak_section:{key}"
        sections[key] = {
            "title": title[:80],
            "lead": lead[:280],
            "bullets": bullets,
        }
    return {"sections": sections}, "ok"


def adversarial_verify(
    analysis: Dict[str, Any],
    *,
    allow_search_pct: bool,
) -> Tuple[bool, str]:
    """Reject fake search % / empty sections."""
    sections = (analysis or {}).get("sections") or {}
    for key in SECTION_KEYS:
        sec = sections.get(key) or {}
        blob = " ".join(
            [str(sec.get("title") or ""), str(sec.get("lead") or "")]
            + list(sec.get("bullets") or [])
        )
        if _FAKE_SEARCH.search(blob) and not allow_search_pct:
            return False, "fake_search_claim"
        if key == "search" and not allow_search_pct:
            # Force honest pending language later in UI; still allow structural section
            pass
    return True, "ok"
