"""P3 discover pattern: test_*editorial*"""
import json

from app.services.inspiration.editorial_schema import (
    adversarial_verify,
    parse_editorial_json,
)
from app.services.inspiration.soft_selection import posting_potential_stub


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
