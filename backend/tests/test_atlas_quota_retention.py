"""Atlas quota red light + JPEG retention helpers."""
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

if "pydantic_settings" not in sys.modules:
    mock_ps = MagicMock()

    class DummyBaseSettings:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    mock_ps.BaseSettings = DummyBaseSettings
    mock_ps.SettingsConfigDict = dict
    sys.modules["pydantic_settings"] = mock_ps

for mod in [
    "yaml", "pytz", "bson", "pymongo", "pymongo.errors", "motor", "motor.motor_asyncio",
]:
    if mod not in sys.modules:
        sys.modules[mod] = MagicMock()

from app.services.automation.topic_retention_cleanup import topic_id_from_jpeg_id
from app.services.observability.mongo_capacity import (
    DEFAULT_LIMIT_GB,
    format_capacity_digest_line,
    is_quota_error,
    storage_limit_gb,
)
from app.services.observability.traffic_light import TrafficLight, evaluate_health


class TestJpegIdParse(unittest.TestCase):
    def test_source_and_repair(self):
        self.assertEqual(
            topic_id_from_jpeg_id("topic_food_20261201010101_0_source_2"),
            "topic_food_20261201010101_0",
        )
        self.assertEqual(
            topic_id_from_jpeg_id("topic_trend_20261201010101_1_repair_abcd"),
            "topic_trend_20261201010101_1",
        )
        self.assertIsNone(topic_id_from_jpeg_id("google_123"))


class TestCapacityDefaults(unittest.TestCase):
    def test_m0_default_limit(self):
        self.assertEqual(DEFAULT_LIMIT_GB, 0.5)
        self.assertEqual(storage_limit_gb(), 0.5)

    def test_quota_error_detect(self):
        self.assertTrue(is_quota_error("you are over your space quota"))
        self.assertTrue(is_quota_error("Writes are blocked on your cluster"))
        self.assertFalse(is_quota_error("timeout"))

    def test_digest_line(self):
        line = format_capacity_digest_line(
            {
                "ok": True,
                "used_pct": 41.2,
                "limit_gb": 0.5,
                "writes_blocked": False,
                "topics_est": 300,
                "jpegs_est": 1200,
                "headroom_days": 8,
                "red": False,
                "warn": False,
            }
        )
        self.assertIn("41.2%", line)
        self.assertIn("0.5GB", line)


class TestTrafficLightQuota(unittest.TestCase):
    def _body(self, **cap):
        blob = {
            "ok": True,
            "used_pct": 40,
            "limit_gb": 0.5,
            "writes_blocked": False,
            "red": False,
            "warn": False,
        }
        blob.update(cap)
        return {
            "status": "healthy",
            "database": {"status": "connected"},
            "cost_controls": {"scheduled_topic_collection": True},
            "topics_today": {"v8_count": 0, "expected": 30},
            "mongo_capacity": blob,
        }

    def test_writes_blocked_is_red_even_if_shortfall(self):
        sig = evaluate_health(self._body(writes_blocked=True, red=True, warn=True))
        self.assertEqual(sig.light, TrafficLight.RED)
        self.assertIn("寫入封鎖", sig.headline)

    def test_quota_full_is_red(self):
        sig = evaluate_health(self._body(red=True, warn=True, used_pct=100))
        self.assertEqual(sig.light, TrafficLight.RED)

    def test_shortfall_still_yellow_when_capacity_ok(self):
        sig = evaluate_health(self._body())
        self.assertEqual(sig.light, TrafficLight.YELLOW)
        self.assertIn("短額", sig.headline)


if __name__ == "__main__":
    unittest.main()
