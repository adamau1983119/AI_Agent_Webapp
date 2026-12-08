"""P2 discover pattern: test_trend*.py — re-export inspiration trend tests."""
from app.services.inspiration.trend_evidence import (
    TREND_STATUS_PENDING,
    empty_trend_evidence,
    has_usable_trend_evidence,
)
from app.services.inspiration.trend_gate import apply_trend_gate, can_claim_search_rising
from app.services.inspiration.trend_evidence import normalize_trend_evidence


def test_trend_pending_not_usable():
    ev = empty_trend_evidence(status=TREND_STATUS_PENDING)
    assert not has_usable_trend_evidence(ev)
    assert not can_claim_search_rising(ev)


def test_trend_gate_hold():
    topic = {"title": "x"}
    apply_trend_gate(topic, empty_trend_evidence())
    assert topic["trend_claim_allowed"] is False
    assert topic["trend_copy_mode"] == "hold_no_evidence"


def test_trend_gate_ok():
    ev = normalize_trend_evidence(
        {"status": "ok", "interest": 70, "seeds": ["a"], "geo": "US"}
    )
    topic = {}
    apply_trend_gate(topic, ev)
    assert topic["trend_claim_allowed"] is True
