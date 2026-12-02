"""
內容去重服務
用於檢測和過濾重複的 RSS 內容，降低重複率

功能：
1. 來源 URL 精確匹配（正規化後）
2. original_title／title 精確匹配（MD5）
3. 標題模糊匹配（相似度）
4. 快取管理（避免重複計算）
"""
import hashlib
import logging
import re
from typing import List, Set, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from collections import deque
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

logger = logging.getLogger(__name__)

_TRACKING_QUERY_KEYS = frozenset(
    {
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
        "fbclid",
        "gclid",
        "mc_cid",
        "mc_eid",
    }
)


def normalize_source_url(url: Optional[str]) -> str:
    """正規化來源 URL：小寫 host、去 www／fragment、剝常見追蹤參數。"""
    raw = (url or "").strip()
    if not raw.startswith("http"):
        return ""
    try:
        parsed = urlparse(raw)
        netloc = (parsed.netloc or "").lower()
        if netloc.startswith("www."):
            netloc = netloc[4:]
        path = parsed.path.rstrip("/") or "/"
        kept = [
            (k, v)
            for k, v in parse_qsl(parsed.query, keep_blank_values=True)
            if k.lower() not in _TRACKING_QUERY_KEYS
        ]
        query = urlencode(kept)
        return urlunparse(
            ((parsed.scheme or "https").lower(), netloc, path, "", query, "")
        )
    except Exception:
        return raw.lower()


class ContentDeduplicator:
    """
    內容去重器

    判定順序：來源 URL → original_title → display title（相容舊呼叫）。
    """

    def __init__(
        self,
        db=None,
        similarity_threshold: float = 0.85,
        cache_size: int = 5000,
        recent_check_limit: int = 500,
    ):
        self.db = db
        self.similarity_threshold = similarity_threshold
        self.cache_size = cache_size
        self.recent_check_limit = recent_check_limit

        self.title_hashes: Set[str] = set()
        self.original_title_hashes: Set[str] = set()
        self.url_hashes: Set[str] = set()
        self.recent_titles: deque = deque(maxlen=cache_size)
        self.recent_original_titles: deque = deque(maxlen=cache_size)
        self.stats = {
            "checked": 0,
            "exact_duplicates": 0,
            "similar_duplicates": 0,
            "unique": 0,
        }
        self._initialized = False

    async def initialize(self):
        """從資料庫載入最近 48h 的 title／original_title／來源 URL。"""
        if self._initialized:
            return

        if self.db is not None:
            try:
                cutoff = datetime.utcnow() - timedelta(hours=48)
                cursor = (
                    self.db.topics.find(
                        {"created_at": {"$gte": cutoff}},
                        {
                            "title": 1,
                            "original_title": 1,
                            "sources": {"$slice": 1},
                            "_id": 0,
                        },
                    )
                    .sort("created_at", -1)
                    .limit(self.cache_size)
                )

                async for doc in cursor:
                    self._remember_keys(
                        title=doc.get("title") or "",
                        original_title=doc.get("original_title") or "",
                        source_url=self._topic_source_url(doc),
                        count_unique=False,
                    )

                logger.info(
                    "去重快取初始化完成: titles=%s originals=%s urls=%s",
                    len(self.title_hashes),
                    len(self.original_title_hashes),
                    len(self.url_hashes),
                )
            except Exception as e:
                logger.warning(f"初始化去重快取失敗: {e}")

        self._initialized = True

    @staticmethod
    def _topic_source_url(topic: Dict[str, Any]) -> str:
        sources = topic.get("sources") or []
        if sources and isinstance(sources[0], dict):
            return str(sources[0].get("url") or "")
        return str(topic.get("source_url") or topic.get("url") or "")

    def _normalize_title(self, title: str) -> str:
        normalized = re.sub(r"[^\w\s\u4e00-\u9fff]", "", title)
        normalized = " ".join(normalized.split())
        return normalized.lower()

    def _hash_title(self, title: str) -> str:
        normalized = self._normalize_title(title)
        return hashlib.md5(normalized.encode("utf-8")).hexdigest()

    def _compute_similarity(self, title1: str, title2: str) -> float:
        norm1 = self._normalize_title(title1)
        norm2 = self._normalize_title(title2)
        return SequenceMatcher(None, norm1, norm2).ratio()

    def _title_exact_hit(self, title: str, hash_set: Set[str]) -> bool:
        if not title or len(title.strip()) < 5:
            return False
        return self._hash_title(title) in hash_set

    def _title_similar_hit(
        self, title: str, recent: deque
    ) -> Tuple[bool, Optional[str]]:
        if not title or len(title.strip()) < 5:
            return False, None
        recent_to_check = list(recent)[-self.recent_check_limit :]
        for existing in recent_to_check:
            similarity = self._compute_similarity(title, existing)
            if similarity >= self.similarity_threshold:
                return True, existing
        return False, None

    def _remember_keys(
        self,
        *,
        title: str,
        original_title: str,
        source_url: str,
        count_unique: bool,
    ) -> None:
        canon_url = normalize_source_url(source_url)
        if canon_url:
            self.url_hashes.add(canon_url)

        orig = (original_title or "").strip()
        if orig and len(orig) >= 5:
            self.original_title_hashes.add(self._hash_title(orig))
            self.recent_original_titles.append(orig)

        disp = (title or "").strip()
        if disp and len(disp) >= 5:
            self.title_hashes.add(self._hash_title(disp))
            self.recent_titles.append(disp)

        if count_unique:
            self.stats["unique"] += 1

    async def is_duplicate(
        self,
        title: str,
        check_similar: bool = True,
        *,
        original_title: Optional[str] = None,
        source_url: Optional[str] = None,
    ) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        檢查是否重複。

        相容舊呼叫：只傳 title。新呼叫可傳 original_title／source_url。
        """
        if not self._initialized:
            await self.initialize()

        self.stats["checked"] += 1

        disp = (title or "").strip()
        orig = (original_title or "").strip()
        canon_url = normalize_source_url(source_url)

        if not disp and not orig and not canon_url:
            return False, None, None
        if disp and len(disp) < 5 and not orig and not canon_url:
            return False, None, None

        if canon_url and canon_url in self.url_hashes:
            self.stats["exact_duplicates"] += 1
            logger.debug(f"URL 重複: {canon_url[:60]}...")
            return True, "url_match", None

        if self._title_exact_hit(orig, self.original_title_hashes):
            self.stats["exact_duplicates"] += 1
            logger.debug(f"original_title 精確重複: {orig[:30]}...")
            return True, "original_exact_match", None

        if check_similar and orig:
            hit, similar = self._title_similar_hit(orig, self.recent_original_titles)
            if hit:
                self.stats["similar_duplicates"] += 1
                return True, "original_similar_match", similar

        if self._title_exact_hit(disp, self.title_hashes):
            self.stats["exact_duplicates"] += 1
            logger.debug(f"精確重複: {disp[:30]}...")
            return True, "exact_match", None

        if check_similar and disp:
            hit, similar = self._title_similar_hit(disp, self.recent_titles)
            if hit:
                self.stats["similar_duplicates"] += 1
                logger.debug(
                    f"相似重複: {disp[:25]}... ≈ {(similar or '')[:25]}..."
                )
                return True, "similar_match", similar

        self._remember_keys(
            title=disp,
            original_title=orig,
            source_url=source_url or "",
            count_unique=True,
        )
        return False, None, None

    async def batch_check(
        self, titles: List[str], check_similar: bool = True
    ) -> List[Dict[str, Any]]:
        results = []
        for title in titles:
            is_dup, reason, similar = await self.is_duplicate(
                title, check_similar=check_similar
            )
            results.append(
                {
                    "title": title,
                    "is_duplicate": is_dup,
                    "reason": reason,
                    "similar_to": similar,
                }
            )
        return results

    def get_stats(self) -> Dict[str, Any]:
        total = self.stats["checked"]
        duplicates = (
            self.stats["exact_duplicates"] + self.stats["similar_duplicates"]
        )
        return {
            "total_checked": total,
            "exact_duplicates": self.stats["exact_duplicates"],
            "similar_duplicates": self.stats["similar_duplicates"],
            "unique": self.stats["unique"],
            "duplicate_rate": (
                f"{(duplicates / total * 100):.1f}%" if total else "0%"
            ),
            "cache_size": len(self.title_hashes),
            "recent_titles_count": len(self.recent_titles),
            "url_cache_size": len(self.url_hashes),
            "original_cache_size": len(self.original_title_hashes),
            "similarity_threshold": self.similarity_threshold,
        }

    def reset_stats(self):
        self.stats = {
            "checked": 0,
            "exact_duplicates": 0,
            "similar_duplicates": 0,
            "unique": 0,
        }

    def clear_cache(self):
        self.title_hashes.clear()
        self.original_title_hashes.clear()
        self.url_hashes.clear()
        self.recent_titles.clear()
        self.recent_original_titles.clear()
        self._initialized = False
        logger.info("去重快取已清空")


class ContentDeduplicationService:
    """內容去重服務（整合到收集流程）"""

    def __init__(self, db=None):
        self.db = db
        self.deduplicator = ContentDeduplicator(db=db)

    async def filter_duplicates(
        self, topics: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        await self.deduplicator.initialize()
        unique: List[Dict[str, Any]] = []
        duplicates: List[Dict[str, Any]] = []

        for topic in topics:
            title = topic.get("title", "")
            is_dup, reason, similar = await self.deduplicator.is_duplicate(
                title,
                original_title=topic.get("original_title"),
                source_url=ContentDeduplicator._topic_source_url(topic),
            )
            if is_dup:
                topic["_duplicate_reason"] = reason
                topic["_similar_to"] = similar
                duplicates.append(topic)
            else:
                unique.append(topic)

        logger.info(
            f"去重完成: {len(unique)} 唯一, {len(duplicates)} 重複 "
            f"(重複率: {len(duplicates) / len(topics) * 100:.1f}%)"
            if topics
            else "去重完成: 0 主題"
        )
        return unique, duplicates

    async def check_before_save(
        self, title: str, category: str = None
    ) -> bool:
        is_dup, _reason, _ = await self.deduplicator.is_duplicate(title)
        return not is_dup

    def get_stats(self) -> Dict[str, Any]:
        return self.deduplicator.get_stats()


_dedup_service: Optional[ContentDeduplicationService] = None


def get_deduplication_service(db=None) -> ContentDeduplicationService:
    global _dedup_service
    if _dedup_service is None:
        _dedup_service = ContentDeduplicationService(db=db)
    return _dedup_service


async def reset_deduplication_service():
    global _dedup_service
    if _dedup_service is not None:
        _dedup_service.deduplicator.clear_cache()
        _dedup_service = None
