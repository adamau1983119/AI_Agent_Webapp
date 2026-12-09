"""editorial_analysis_i18n: pregen/backfill + open-path cache read. MD-M2 ≤150."""
from __future__ import annotations

import logging
from typing import Any, Dict, Iterable, List, Optional, Tuple

from app.services.inspiration.editorial_analysis_service import (
    EDITORIAL_PROMPT_VERSION,
    generate_editorial_analysis,
)
from app.services.inspiration.trend_evidence import has_inspiration_pipeline_marker
from app.services.repositories.topic_repository import TopicRepository
from app.utils.logger import log_cost_event
from app.utils.topic_languages import supported_languages

logger = logging.getLogger(__name__)


def _anchors(topic: Dict[str, Any], lang: str) -> Tuple[str, str]:
    titles = topic.get("titles_i18n") or {}
    descs = topic.get("description_i18n") or {}
    title = str(
        (titles.get(lang) if isinstance(titles, dict) else None)
        or topic.get("title")
        or ""
    ).strip()
    summary = str(
        (descs.get(lang) if isinstance(descs, dict) else None)
        or topic.get("summary_flash")
        or topic.get("description")
        or title
    ).strip()
    return title, summary


def cache_is_fresh(entry: Any) -> bool:
    if not isinstance(entry, dict):
        return False
    if entry.get("status") != "ok" or not entry.get("analysis"):
        return False
    return entry.get("prompt_version") == EDITORIAL_PROMPT_VERSION


def read_fresh_editorial(topic: Dict[str, Any], language: str) -> Optional[Dict[str, Any]]:
    """Open-path: return fresh cache for UI language, or None (no LLM)."""
    cache = topic.get("editorial_analysis_i18n") or {}
    if not isinstance(cache, dict):
        return None
    entry = cache.get(language)
    if cache_is_fresh(entry):
        return entry if isinstance(entry, dict) else None
    return None


async def ensure_editorial_cached(
    topic_id: str,
    *,
    languages: Optional[Iterable[str]] = None,
    topic_repo: Optional[TopicRepository] = None,
) -> Dict[str, Any]:
    """Pregen/backfill editorial for langs. Failures skip; never raises for AI."""
    repo = topic_repo or TopicRepository()
    topic = await repo.get_topic_by_id(topic_id)
    if not topic:
        return {"topic_id": topic_id, "status": "missing"}
    if not has_inspiration_pipeline_marker(topic):
        return {"topic_id": topic_id, "status": "skip_legacy"}
    langs: List[str] = list(languages or supported_languages())
    cache = dict(topic.get("editorial_analysis_i18n") or {})
    wrote = 0
    holds = 0
    for lang in langs:
        if cache_is_fresh(cache.get(lang)):
            continue
        title, summary = _anchors(topic, lang)
        result = await generate_editorial_analysis(
            title=title,
            summary_flash=summary,
            category=str(
                getattr(topic.get("category"), "value", None)
                or topic.get("category")
                or ""
            ),
            language=lang,
            trend_evidence=topic.get("trend_evidence"),
            topic_id=topic_id,
        )
        cache[lang] = result
        if result.get("status") == "ok":
            wrote += 1
        else:
            holds += 1
            logger.warning(
                "editorial pregen hold %s lang=%s reason=%s",
                topic_id,
                lang,
                result.get("reason"),
            )
    try:
        await repo.update_topic(topic_id, {"editorial_analysis_i18n": cache})
    except Exception as e:
        logger.warning("editorial cache write fail %s: %s", topic_id, e)
        return {"topic_id": topic_id, "status": "write_fail", "wrote": wrote}
    log_cost_event(
        "EDITORIAL_CACHE_ENSURE",
        topic_id=topic_id,
        wrote=wrote,
        holds=holds,
        prompt_version=EDITORIAL_PROMPT_VERSION,
    )
    return {"topic_id": topic_id, "status": "ok", "wrote": wrote, "holds": holds}


async def ensure_editorial_for_topics(topic_ids: List[str]) -> Dict[str, Any]:
    ok = fail = 0
    for tid in topic_ids:
        try:
            r = await ensure_editorial_cached(tid)
            if r.get("status") == "ok":
                ok += 1
            else:
                fail += 1
        except Exception as e:
            fail += 1
            logger.warning("editorial ensure fail %s: %s", tid, e)
    return {"status": "ok", "ok": ok, "fail": fail, "n": len(topic_ids)}
