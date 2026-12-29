"""Image search provider order — DeepSeek first, Google fallback, no DuckDuckGo."""
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.models.image import ImageSource
from app.services.images.exceptions import ImageSearchError
from app.services.images.image_service_manager import ImageServiceManager


class TestImageServiceManager(unittest.IsolatedAsyncioTestCase):
    async def test_search_tries_deepseek_before_google(self):
        mgr = ImageServiceManager()
        deepseek_images = [
            {"id": "ds_1", "url": "https://example.com/a.jpg", "source": "DeepSeek Search"}
        ]
        with patch.object(
            mgr.deepseek_search, "search_images", AsyncMock(return_value=deepseek_images)
        ) as mock_ds, patch.object(
            mgr.google_custom_search, "search_images", AsyncMock(return_value=[])
        ) as mock_google:
            result = await mgr.search_images("fashion", trace_id="t1")

        mock_ds.assert_awaited_once()
        mock_google.assert_not_awaited()
        self.assertEqual(len(result["items"]), 1)
        self.assertEqual(result["source"], ImageSource.DEEPSEEK_SEARCH.value)

    async def test_search_falls_back_to_google(self):
        mgr = ImageServiceManager()
        google_images = [
            {"id": "google_1", "url": "https://example.com/a.jpg", "source": "Google Custom Search"}
        ]
        with patch.object(
            mgr.deepseek_search, "search_images", AsyncMock(return_value=[])
        ), patch.object(
            mgr.google_custom_search, "search_images", AsyncMock(return_value=google_images)
        ) as mock_google:
            result = await mgr.search_images("fashion", trace_id="t1b")

        mock_google.assert_awaited_once()
        self.assertEqual(result["source"], ImageSource.GOOGLE_CUSTOM_SEARCH.value)

    async def test_search_no_duckduckgo_fallback(self):
        mgr = ImageServiceManager()
        with patch.object(
            mgr.deepseek_search, "search_images", AsyncMock(return_value=[])
        ), patch.object(
            mgr.google_custom_search, "search_images", AsyncMock(side_effect=Exception("no key"))
        ), patch.object(
            mgr.unsplash, "search_images", AsyncMock(side_effect=ValueError("no key"))
        ), patch.object(
            mgr.pexels, "search_images", AsyncMock(side_effect=ValueError("no key"))
        ), patch.object(
            mgr.pixabay, "search_images", AsyncMock(side_effect=ValueError("no key"))
        ):
            result = await mgr.search_images("test", trace_id="t2")

        sources = [a["source"] for a in result["attempts"]]
        self.assertNotIn("DuckDuckGo", sources)
        self.assertEqual(result["items"], [])

    async def test_unsupported_source_rejects_duckduckgo(self):
        mgr = ImageServiceManager()
        with self.assertRaises(ImageSearchError):
            await mgr.search_images("test", source=ImageSource.DUCKDUCKGO)


if __name__ == "__main__":
    unittest.main()
