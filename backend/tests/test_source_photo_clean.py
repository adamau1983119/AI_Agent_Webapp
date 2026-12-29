"""Unit tests for source photo identity and unique picking."""
import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.images.source_photo_clean import (
    photo_identity,
    unique_image_docs,
    unique_photo_urls,
)


class TestSourcePhotoClean(unittest.TestCase):
    def test_takeout_intro_variants_are_one_photo(self):
        large = "https://www.thetakeout.com/img/gallery/x/l-intro-1798125307.jpg"
        small = "https://www.thetakeout.com/img/gallery/x/intro-1798125307.jpg"
        webp = "https://www.thetakeout.com/img/gallery/x/intro-1798125307.webp"
        self.assertEqual(photo_identity(large), photo_identity(small))
        self.assertEqual(photo_identity(small), photo_identity(webp))
        urls = unique_photo_urls([small, large, webp, small])
        self.assertEqual(urls, [large])

    def test_keeps_distinct_products(self):
        urls = unique_photo_urls(
            [
                "https://cdn.example/l-intro-1.jpg",
                "https://cdn.example/intro-1.jpg",
                "https://cdn.example/chicken-tikka-masala-2.jpg",
                "https://cdn.example/cauliflower-gnocchi-3.jpg",
            ]
        )
        self.assertEqual(len(urls), 3)

    def test_unique_docs_keeps_first_order(self):
        docs = unique_image_docs(
            [
                {"url": "https://cdn.example/intro-1.jpg", "order": 1},
                {"url": "https://cdn.example/l-intro-1.jpg", "order": 0},
                {"url": "https://cdn.example/product-2.jpg", "order": 2},
            ]
        )
        self.assertEqual(len(docs), 2)
        self.assertEqual(docs[0]["order"], 0)
        self.assertIn("l-intro-1.jpg", docs[0]["url"])


if __name__ == "__main__":
    unittest.main()
