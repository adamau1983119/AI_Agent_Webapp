"""P1–P6 inspiration / trend gate / editorial schema unit tests."""
from app.config.feed_roles import FINANCE_ROLES, get_role_distribution
from app.models.topic import Category
from app.services.inspiration.soft_selection import (
    fashion_soft_multiplier,
    posting_potential_stub,
)
from app.services.inspiration.trend_evidence import (
    TREND_STATUS_PENDING,
    empty_trend_evidence,
    has_inspiration_pipeline_marker,
    has_usable_trend_evidence,
    normalize_trend_evidence,
)
from app.services.inspiration.trend_gate import apply_trend_gate, can_claim_search_rising
from app.services.inspiration.editorial_schema import (
    adversarial_verify,
    parse_editorial_json,
)


def test_finance_p1_distribution():
    dist = get_role_distribution(Category.FINANCE)
    assert dist == {
        "us_equity_feature": 3,
        "jp_equity": 2,
        "earnings_feature": 1,
    }
    assert "tw_equity" not in dist
    assert "tw_equity" in FINANCE_ROLES


def test_fashion_soft_downweight_royal():
    assert fashion_soft_multiplier("Monaco Royal Family fashion") < 1.0
    assert fashion_soft_multiplier("K-Beauty serum tutorial", "fashion") > 1.0


def test_trend_evidence_pending_not_usable():
    ev = empty_trend_evidence(status=TREND_STATUS_PENDING)
    assert not has_usable_trend_evidence(ev)
    assert not can_claim_search_rising(ev)


def test_legacy_card_no_inspiration_pipeline_marker():
    assert not has_inspiration_pipeline_marker({})
    assert not has_inspiration_pipeline_marker({"title": "old"})
    assert not has_inspiration_pipeline_marker({"trend_evidence": None})
    assert has_inspiration_pipeline_marker(
        {"trend_evidence": empty_trend_evidence(status=TREND_STATUS_PENDING)}
    )


def test_trend_gate_hold_without_evidence():
    topic = {"title": "SUBU x Sandy Liang"}
    apply_trend_gate(topic, empty_trend_evidence())
    assert topic["trend_claim_allowed"] is False
    assert topic["is_trend_alert"] is False
    assert topic["trend_copy_mode"] == "hold_no_evidence"


def test_trend_gate_rising_with_ok_evidence():
    ev = normalize_trend_evidence(
        {
            "status": "ok",
            "interest": 72,
            "wow": 12,
            "geo": "JP",
            "seeds": ["SUBU"],
            "source": "trends",
            "fetched_at": "2026-12-08T00:00:00Z",
        }
    )
    assert has_usable_trend_evidence(ev)
    topic = {}
    apply_trend_gate(topic, ev)
    assert topic["trend_claim_allowed"] is True
    assert topic["trend_copy_mode"] == "rising_ok"


def test_posting_potential_search_zero_without_evidence():
    pp = posting_potential_stub(0.8, has_trend_evidence=False)
    assert pp["dims"]["search"] == 0.0
    assert pp["weights"]["posting"] == 0.40


def test_editorial_json_parse_and_verify():
    sample = {
        "brand": {
            "title": "品牌",
            "lead": "niche 聯名。",
            "bullets": ["類比 UGG", "不像 Nike", "成熟度 cult"],
        },
        "search": {
            "title": "為何給卡",
            "lead": "尚無 Trends 證據。",
            "bullets": ["pending", "勿寫上升", "RSS 來源"],
        },
        "audience": {
            "title": "觀眾",
            "lead": "日系穿搭粉絲。",
            "bullets": ["JP 市場", "聯名控", "保暖鞋"],
        },
        "angle": {
            "title": "觀點",
            "lead": "談增量非科普。",
            "bullets": ["造型差異", "價格值不值得", "疲勞風險"],
        },
    }
    import json

    parsed, reason = parse_editorial_json(json.dumps(sample))
    assert reason == "ok" and parsed
    ok, v = adversarial_verify(parsed, allow_search_pct=False)
    assert ok and v == "ok"


def test_editorial_rejects_fake_search_pct():
    bad = {
        "brand": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
        "search": {
            "title": "s",
            "lead": "因 SUBU 搜尋上升出卡 80%",
            "bullets": ["search rising 40%", "x", "y"],
        },
        "audience": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
        "angle": {"title": "a", "lead": "b", "bullets": ["1", "2", "3"]},
    }
    ok, reason = adversarial_verify({"sections": bad}, allow_search_pct=False)
    assert not ok
    assert reason == "fake_search_claim"
