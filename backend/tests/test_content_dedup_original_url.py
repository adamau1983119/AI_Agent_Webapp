"""ContentDeduplicator：original_title／URL 去重（Flash 中譯微差不可放行）。"""
from __future__ import annotations

import unittest

from app.services.content_deduplication import (
    ContentDeduplicator,
    normalize_source_url,
)


class TestNormalizeSourceUrl(unittest.TestCase):
    def test_strips_tracking_and_www(self):
        a = normalize_source_url(
            "https://www.Example.com/path/story?utm_source=x&id=1#frag"
        )
        b = normalize_source_url("https://example.com/path/story?id=1")
        self.assertEqual(a, b)


class TestContentDedupOriginalUrl(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.dedup = ContentDeduplicator(db=None)
        await self.dedup.initialize()

    async def test_same_original_different_zh_is_dup(self):
        first = await self.dedup.is_duplicate(
            "找到你的 Spotify 音樂雙胞胎",
            original_title=(
                "Someone made a website to help you find your "
                "Spotify Wrapped Audio Twin"
            ),
            source_url="https://example.com/spotify-twin",
        )
        second = await self.dedup.is_duplicate(
            "有人做了個網站，幫你找到 Spotify 年度回顧的音樂雙胞胎",
            original_title=(
                "Someone made a website to help you find your "
                "Spotify Wrapped Audio Twin"
            ),
            source_url="https://example.com/spotify-twin?utm_source=rss",
        )
        self.assertFalse(first[0])
        self.assertTrue(second[0])
        self.assertIn(second[1], ("original_exact_match", "url_match"))

    async def test_same_url_different_titles_is_dup(self):
        first = await self.dedup.is_duplicate(
            "標題甲",
            original_title="Alpha headline one",
            source_url="https://news.example.com/a/1",
        )
        second = await self.dedup.is_duplicate(
            "標題乙完全不同措辭",
            original_title="Beta headline totally other",
            source_url="https://www.news.example.com/a/1?fbclid=zzz",
        )
        self.assertFalse(first[0])
        self.assertTrue(second[0])
        self.assertEqual(second[1], "url_match")

    async def test_unrelated_titles_not_dup(self):
        first = await self.dedup.is_duplicate(
            "麥當勞未來店",
            original_title="McDonalds Of The Future",
            source_url="https://food.example.com/mcd",
        )
        second = await self.dedup.is_duplicate(
            "護心小運動",
            original_title="5 Daily Exercises Women Over 65",
            source_url="https://food.example.com/heart",
        )
        self.assertFalse(first[0])
        self.assertFalse(second[0])

    async def test_legacy_title_only_still_works(self):
        first = await self.dedup.is_duplicate("Nike 新鞋發表會現場直擊")
        second = await self.dedup.is_duplicate("Nike 新鞋發表會現場直擊！！")
        self.assertFalse(first[0])
        self.assertTrue(second[0])


if __name__ == "__main__":
    unittest.main()
