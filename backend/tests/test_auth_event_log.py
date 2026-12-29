"""Sanitize browse ids; auth ledger must not raise on bad input."""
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

from app.services.auth_event_log import sanitize_browse_id  # noqa: E402


class AuthEventLogTests(unittest.TestCase):
    def test_accepts_guest_uuid(self):
        self.assertEqual(
            sanitize_browse_id("guest_aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"),
            "guest_aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
        )

    def test_rejects_user_id_and_email(self):
        self.assertIsNone(sanitize_browse_id("user_abc"))
        self.assertIsNone(sanitize_browse_id("a@b.com"))
        self.assertIsNone(sanitize_browse_id(""))
        self.assertIsNone(sanitize_browse_id(None))


if __name__ == "__main__":
    unittest.main()
