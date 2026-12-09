"""P3 discover pattern: test_*editorial*"""
import json

from app.services.inspiration.editorial_analysis_service import EDITORIAL_PROMPT_VERSION
from app.services.inspiration.editorial_cache import (
    cache_is_fresh,
    read_fresh_editorial,
)
from app.services.inspiration.editorial_schema import (
    adversarial_verify,
    parse_editorial_json,
)
from app.services.inspiration.soft_selection import posting_potential_stub


def test_cache_fresh_requires_prompt_version():
    assert not cache_is_fresh({"status": "ok", "analysis": {"sections": {}}})
    assert cache_is_fresh(
        {
            "status": "ok",
            "analysis": {"sections": {}},
            "prompt_version": EDITORIAL_PROMPT_VERSION,
        }
    )
    assert EDITORIAL_PROMPT_VERSION == "editorial_v3"


def test_read_fresh_editorial_open_path_no_stale():
    """Open path: only current prompt_version; stale/missing → None (hold)."""
    fresh = {
        "status": "ok",
        "analysis": {"sections": {}},
        "prompt_version": EDITORIAL_PROMPT_VERSION,
    }
    stale = {
        "status": "ok",
        "analysis": {"sections": {}},
        "prompt_version": "editorial_v2",
    }
    topic = {
        "editorial_analysis_i18n": {
            "zh-TW": fresh,
            "en": stale,
        }
    }
    assert read_fresh_editorial(topic, "zh-TW") is fresh
    assert read_fresh_editorial(topic, "en") is None
    assert read_fresh_editorial(topic, "ja") is None
    assert read_fresh_editorial({}, "zh-TW") is None


def test_editorial_parse_ok():
    sample = {
        "brand": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
        "search": {"title": "a", "lead": "pending", "bullets": ["1", "2", "3"]},
        "audience": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
        "angle": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
    }
    parsed, reason = parse_editorial_json(json.dumps(sample))
    assert reason == "ok" and parsed
    ok, _ = adversarial_verify(parsed, allow_search_pct=False)
    assert ok


def test_editorial_trim_bullets_to_three():
    sample = {
        "brand": {"title": "a", "lead": "b", "bullets": ["1", "2", "3", "4", "5"]},
        "search": {"title": "a", "lead": "b", "bullets": ["1", "2", "3", "4"]},
        "audience": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
        "angle": {"title": "a", "lead": "b", "bullets": ["1", "2", "3", "x"]},
    }
    parsed, reason = parse_editorial_json(json.dumps(sample))
    assert reason == "ok" and parsed
    for key in ("brand", "search", "audience", "angle"):
        assert len(parsed["sections"][key]["bullets"]) == 3


def test_editorial_reject_fake_pct():
    bad = {
        "brand": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
        "search": {
            "title": "a",
            "lead": "因搜尋上升出卡",
            "bullets": ["search rising 40%", "x", "y"],
        },
        "audience": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
        "angle": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
    }
    ok, reason = adversarial_verify({"sections": bad}, allow_search_pct=False)
    assert not ok and reason == "fake_search_claim"


def test_posting_search_zero():
    pp = posting_potential_stub(0.8, has_trend_evidence=False)
    assert pp["dims"]["search"] == 0.0
