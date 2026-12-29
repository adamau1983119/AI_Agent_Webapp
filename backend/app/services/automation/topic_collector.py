"""
主題收集器服務 v3.2
從各種來源（RSS、新聞、社交媒體等）收集熱門話題
使用角色分配策略確保內容來源多樣性

Phase 6 整合：
- OriginalImageExtractor: 從 RSS entry 提取原文照片
- HashtagExtractor: 提取 hashtags（正則 + 品牌匹配）
- DualWriteService: 雙寫機制（articles + topics）

v3.2 更新（2026-01-30）：
- ContentDeduplicator: 內容去重服務（哈希 + 相似度）
"""
import logging
import httpx
from typing import List, Dict, Any, Optional, Set, Tuple
from datetime import datetime
from collections import Counter

from app.models.topic import Category, SourceInfo
from app.config.feed_roles import (
    get_roles_for_category,
    get_role_distribution,
    get_source_weight,
    get_all_feeds_for_category,
)
from app.services.scoring_service import ScoringService, DiversityScorer
from app.services.repositories.feed_health_repository import FeedHealthRepository
from app.services.feed_health_service import FeedHealthService

# Phase 6 整合
from app.services.automation.image_extractor import OriginalImageExtractor
from app.services.hashtag_extractor import HashtagExtractor
from app.services.migration.dual_write import DualWriteService
from app.models.article import (
    Article,
    ArticleCategory,
    ArticleImages,
    ImagePreview,
    ArticleSourceInfo,
)

# v3.2: 內容去重服務
from app.services.content_deduplication import ContentDeduplicator

try:
    import feedparser
except ImportError:
    feedparser = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

logger = logging.getLogger(__name__)


class TopicCollector:
    """
    主題收集器 v3.2 - 支援角色分配策略 + 健康監控 + Phase 6 整合 + 去重
    
    Phase 6 新增功能：
    - 從 RSS entry 提取原文照片（OriginalImageExtractor）
    - 提取 hashtags（HashtagExtractor）
    - 雙寫機制（DualWriteService）
    
    v3.2 新增功能：
    - 內容去重（ContentDeduplicator）
    """
    
    def __init__(self, db=None, enable_dual_write: bool = True, enable_dedup: bool = True):
        """
        初始化主題收集器
        
        Args:
            db: MongoDB 資料庫實例
            enable_dual_write: 是否啟用雙寫機制（同時寫入 articles + topics）
            enable_dedup: 是否啟用內容去重（預設啟用）
        """
        self.db = db
        
        # 評分服務
        self.scoring_service = ScoringService()
        self.diversity_scorer = DiversityScorer()
        
        # 健康監控服務
        self.health_repo = FeedHealthRepository()
        self.health_service = FeedHealthService(self.health_repo)
        
        # Phase 6 新增：圖片提取器
        self.image_extractor = OriginalImageExtractor()
        
        # Phase 6 新增：雙寫服務
        self.enable_dual_write = enable_dual_write
        self.dual_write_service = DualWriteService(db=db) if enable_dual_write else None
        
        # v3.2 新增：內容去重服務
        self.enable_dedup = enable_dedup
        self.deduplicator = ContentDeduplicator(db=db) if enable_dedup else None
        
        # 備用關鍵字（當 RSS 無法取得時使用）
        self.fallback_keywords = {
            Category.FASHION: [
                "2025春夏時尚趨勢", "可持續時尚", "復古風格回歸",
                "街頭時尚", "時尚科技", "環保時尚",
                "設計師系列", "名人穿搭", "時裝週", "潮流配件"
            ],
            Category.FOOD: [
                "香港美食推薦", "街頭小吃", "傳統美食",
                "新興餐廳", "美食趨勢", "健康飲食",
                "異國料理", "甜點推薦", "深夜食堂", "週末早午餐"
            ],
            Category.TREND: [
                "AI技術發展", "可持續發展", "社會趨勢",
                "科技創新", "文化現象", "生活方式",
                "數位轉型", "未來工作", "元宇宙", "綠色科技"
            ],
        }
    
    async def collect_topics(
        self,
        category: Category,
        count: int = 10,
        use_fallback: bool = True,
        display_language: str = "zh-TW"
    ) -> List[Dict[str, Any]]:
        """
        收集主題（使用角色分配策略 + 去重）
        
        Args:
            category: 主題分類
            count: 需要收集的主題數量（預設 10）
            use_fallback: 如果 RSS 失敗，是否使用備用關鍵字
            
        Returns:
            主題列表（已去重）
        """
        topics = []
        
        # v3.2: 初始化去重器
        if self.enable_dedup and self.deduplicator:
            await self.deduplicator.initialize()
        
        try:
            # 使用角色分配策略收集（多收集一些以補償去重損失）
            target_count = int(count * 1.5) if self.enable_dedup else count
            rss_topics = await self._collect_by_roles(
                category, target_count, display_language=display_language
            )
            topics.extend(
                await self._filter_unique_topics(rss_topics)
            )

            # 去重後仍不足：同輪再擴大收集一次（不開 AI keyword fallback）
            if self.enable_dedup and self.deduplicator and len(topics) < count:
                need = count - len(topics)
                logger.warning(
                    f"去重後唯一主題不足（{len(topics)}/{count}），"
                    f"同輪再撈一輪（目標 +{need}）"
                )
                retry_target = max(int(need * 2.5), need + 2)
                more = await self._collect_by_roles(
                    category, retry_target, display_language=display_language
                )
                topics.extend(await self._filter_unique_topics(more))

            # 計算多樣性分數（空清單必須含 passed，避免 KeyError 中斷補產）
            diversity_report = self.diversity_scorer.get_diversity_report(topics)
            logger.info(
                f"多樣性報告: score={diversity_report['score']}, "
                f"sources={diversity_report['unique_sources']}, "
                f"status={diversity_report['status']}"
            )
            if not diversity_report.get("passed", False):
                logger.warning(
                    f"⚠️ 多樣性分數不足: {diversity_report['score']} < 0.6"
                )

            # 如果收集到足夠的主題，返回
            if len(topics) >= count:
                if self.enable_dedup and self.deduplicator:
                    stats = self.deduplicator.get_stats()
                    logger.info(f"📊 去重統計: {stats['duplicate_rate']} 重複率")
                from app.services.automation.topic_visible_floor import apply_visible_floor
                apply_visible_floor(topics)
                return topics[:count]

            # 如果不足且允許使用備用方案，使用備用關鍵字生成主題
            from app.utils.cost_controls import ai_topic_fallback_enabled
            if use_fallback and ai_topic_fallback_enabled() and len(topics) < count:
                logger.info(f"主題不足 ({len(topics)}/{count})，使用備用關鍵字補充")
                fallback_topics = await self._generate_from_keywords(
                    category,
                    count - len(topics)
                )
                topics.extend(fallback_topics)
            elif use_fallback and not ai_topic_fallback_enabled() and len(topics) < count:
                logger.info(
                    f"主題不足 ({len(topics)}/{count})，"
                    f"AI 備援已關閉 (ENABLE_AI_TOPIC_FALLBACK=false)"
                )

        except Exception as e:
            logger.error(f"收集主題失敗: {e}")
            from app.utils.cost_controls import ai_topic_fallback_enabled
            if use_fallback and ai_topic_fallback_enabled():
                topics = await self._generate_from_keywords(category, count)
        
        from app.services.automation.topic_visible_floor import apply_visible_floor
        apply_visible_floor(topics)
        return topics[:count]

    async def _filter_unique_topics(
        self, rss_topics: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """去重過濾；比 original_title／來源 URL／譯文 title。未啟用則原樣回傳。"""
        if not (self.enable_dedup and self.deduplicator):
            return list(rss_topics)
        unique_topics: List[Dict[str, Any]] = []
        duplicate_count = 0
        for topic in rss_topics:
            title = topic.get("title", "")
            original_title = topic.get("original_title") or ""
            sources = topic.get("sources") or []
            source_url = ""
            if sources and isinstance(sources[0], dict):
                source_url = str(sources[0].get("url") or "")
            is_dup, reason, _similar = await self.deduplicator.is_duplicate(
                title,
                original_title=original_title,
                source_url=source_url,
            )
            if is_dup:
                duplicate_count += 1
                label = (original_title or title or source_url)[:30]
                logger.debug(f"🔄 跳過重複: {label}... ({reason})")
            else:
                unique_topics.append(topic)
        if duplicate_count > 0:
            logger.info(
                f"🔄 去重: {duplicate_count} 個重複, {len(unique_topics)} 個唯一"
            )
        return unique_topics

    async def _collect_by_roles(
        self,
        category: Category,
        count: int,
        display_language: str = "zh-TW",
        _select_mode: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        使用角色分配策略收集主題
        
        每個角色分配固定數量的主題，確保來源多樣性
        selection.mode=off 時行為與舊路徑相同；enforce 不足則 fail-open。
        """
        from app.services.automation.topic_card_select_config import (
            cold_slot_count,
            selection_mode,
        )

        topics = []
        roles = get_roles_for_category(category)
        role_distribution = get_role_distribution(category)
        mode = _select_mode if _select_mode is not None else selection_mode()
        
        if not roles:
            logger.warning(f"分類 {category.value} 沒有配置角色，使用舊版收集方式")
            return await self._collect_from_rss_legacy(category, count)
        
        # 導入文章提取器
        from app.utils.article_extractor import ArticleExtractor
        extractor = ArticleExtractor()
        used_sources: Optional[Set[str]] = set() if mode == "enforce" else None
        role_items = list(role_distribution.items())
        n_cold = cold_slot_count(count) if mode == "enforce" else 0
        cold_from = max(0, len(role_items) - n_cold)
        
        async with httpx.AsyncClient(timeout=15.0) as client:
            for i, (role_name, role_count) in enumerate(role_items):
                feeds = roles.get(role_name, [])
                if not feeds:
                    logger.warning(f"角色 {role_name} 沒有配置 Feed")
                    continue
                
                logger.info(f"從角色 '{role_name}' 收集 {role_count} 個主題")
                role_topics = await self._collect_from_role(
                    client=client,
                    extractor=extractor,
                    category=category,
                    feeds=feeds,
                    count=role_count,
                    role_name=role_name,
                    display_language=display_language,
                    used_sources=used_sources,
                    enforce=(mode == "enforce"),
                    prefer_secondary=(mode == "enforce" and i >= cold_from and n_cold > 0),
                )
                topics.extend(role_topics)
                if mode == "shadow":
                    from app.services.automation.topic_card_select import log_shadow_batch
                    log_shadow_batch(role_topics, category)
                
                logger.info(f"角色 '{role_name}' 收集完成: {len(role_topics)} 個主題")

        if mode == "enforce" and len(topics) < count:
            from app.services.automation.topic_card_select import merge_legacy_fill
            legacy = await self._collect_by_roles(
                category, count, display_language, _select_mode="off"
            )
            topics = merge_legacy_fill(topics, legacy, count)
        
        from app.services.automation.topic_visible_floor import apply_visible_floor
        apply_visible_floor(topics)
        return topics
    
    async def _collect_from_role(
        self,
        client: httpx.AsyncClient,
        extractor,
        category: Category,
        feeds: List[Tuple[str, str, float]],
        count: int,
        role_name: str,
        display_language: str = "zh-TW",
        used_sources: Optional[Set[str]] = None,
        enforce: bool = False,
        prefer_secondary: bool = False,
    ) -> List[Dict[str, Any]]:
        """
        從單一角色的 Feed 列表收集主題（含健康監控 + Phase 6 整合）
        
        Args:
            client: HTTP 客戶端
            extractor: 文章提取器
            category: 分類
            feeds: [(來源名稱, URL, 權重), ...]
            count: 需要收集的數量
            role_name: 角色名稱
            
        Phase 6 整合：
        - 使用 OriginalImageExtractor 提取原文照片
        - 使用 HashtagExtractor 提取 hashtags
        - 使用 DualWriteService 雙寫到 articles + topics
        """
        topics = []
        
        # Phase 6: 初始化 HashtagExtractor
        hashtag_extractor = HashtagExtractor(category=category.value)
        
        feed_iter = list(reversed(feeds)) if prefer_secondary else feeds
        for source_name, feed_url, source_weight in feed_iter:
            if len(topics) >= count:
                break
            
            # 健康監控：檢查是否暫停
            try:
                if await self.health_service.should_skip_feed(feed_url):
                    logger.warning(f"⏸️ 跳過暫停的來源: {source_name} ({feed_url})")
                    continue
            except Exception as e:
                logger.debug(f"健康檢查失敗，繼續抓取: {e}")
            
            try:
                logger.info(f"嘗試從 {source_name} ({feed_url}) 收集主題")
                response = await client.get(feed_url)
                response.raise_for_status()
                
                feed = feedparser.parse(response.text)
                feed_title = feed.feed.get("title", source_name)
                
                # 處理每個條目。多看幾則，不過關就換下一則，仍停在這個角色的配額。
                scan_n = count * 8
                if enforce:
                    try:
                        from app.services.automation.topic_card_select_config import (
                            candidate_factor,
                        )
                        scan_n = count * candidate_factor()
                    except Exception:
                        scan_n = count * 2
                for entry in feed.entries[:scan_n]:  # 取更多以便過濾
                    if len(topics) >= count:
                        break
                    
                    title = entry.get("title", "")
                    link = entry.get("link", "")
                    
                    if not title or not link:
                        continue

                    if enforce:
                        try:
                            from app.services.automation.topic_card_gates import (
                                should_skip_entry,
                            )
                            from app.services.automation.topic_card_select_config import (
                                max_per_source,
                            )
                            reason = should_skip_entry(
                                title,
                                link,
                                category,
                                source_name,
                                used_sources,
                                max_per_source(),
                            )
                            if reason:
                                logger.info(
                                    f"TOPIC_CARD_SELECT skip {reason}: {title[:80]}"
                                )
                                continue
                        except Exception as e:
                            logger.warning(
                                f"TOPIC_CARD_SELECT gate error, keep entry: {e}"
                            )
                    
                    # 過濾優惠券/折扣文章
                    if category == Category.TREND and self._is_deal_or_coupon_article(title, link):
                        logger.info(f"🚫 跳過優惠券文章: {title}")
                        continue
                    
                    # Phase 6: 從 RSS entry 提取原文照片
                    preview_images = self.image_extractor.extract_from_entry(entry, source_name)
                    logger.debug(f"提取到 {len(preview_images)} 張原文照片")
                    
                    # 提取關鍵字（舊版）
                    keywords = self._extract_keywords(title, category)
                    
                    # Phase 6: 使用 HashtagExtractor 提取更精確的 hashtags
                    content_text = ""
                    if entry.get("content"):
                        content_text = entry["content"][0].get("value", "") if isinstance(entry.get("content"), list) else ""
                    elif entry.get("summary"):
                        content_text = entry.get("summary", "")
                    
                    hashtags = hashtag_extractor.extract(
                        title=title,
                        content=content_text,
                        existing_keywords=keywords
                    )
                    logger.debug(f"提取到 {len(hashtags)} 個 hashtags: {hashtags[:5]}")
                    
                    # 翻譯標題並生成摘要（支援多語言）
                    translated_title, description = await self._translate_title(title, category, display_language)
                    
                    # Guard B：RSS content 優先；HTTP 殼不當成功正文（寬門仍建卡）
                    from app.utils.article_body_resolve import resolve_article_body

                    article_info = await resolve_article_body(
                        extractor, link, rss_html=content_text
                    )
                    
                    # 構建來源資訊
                    source_info = {
                        "type": "rss",
                        "name": feed_title,
                        "url": link,
                        "title": translated_title,
                        "original_title": title,
                        "fetched_at": datetime.utcnow(),
                        "verified": True,
                        "keywords": keywords,
                        "role": role_name,
                        "source_weight": source_weight,
                    }
                    
                    # 合併圖片來源
                    all_images = [img["url"] for img in preview_images]
                    if article_info.get("images"):
                        for img_url in article_info["images"]:
                            if img_url not in all_images:
                                all_images.append(img_url)
                    from app.services.images.source_photo_clean import unique_photo_urls

                    all_images = unique_photo_urls(all_images)
                    if article_info.get("original_content"):
                        from app.utils.article_extract_quality import body_is_storable

                        body = article_info.get("original_content") or ""
                        if body_is_storable(body):
                            source_info["original_content"] = body
                    if article_info.get("language"):
                        source_info["language"] = article_info.get("language")
                    if article_info.get("style"):
                        style_info = article_info.get("style")
                        source_info["style"] = style_info if isinstance(style_info, dict) else style_info
                    
                    source_info["images"] = all_images
                    
                    # 計算文章評分
                    article_data = {
                        "title": translated_title,
                        "source": source_name,
                        "source_name": source_name,
                        "images": all_images,
                        "summary": description,
                        "original_content": source_info.get("original_content"),
                        "keywords": keywords,
                        "hashtags": hashtags,  # Phase 6: 添加 hashtags
                        "published": entry.get("published_parsed"),
                        "fetched_at": datetime.utcnow(),
                    }
                    
                    score_result = self.scoring_service.compute_score(article_data, category)

                    from app.services.inspiration.trend_evidence import fetch_trend_evidence
                    from app.services.inspiration.trend_gate import apply_trend_gate
                    from app.services.inspiration.soft_selection import posting_potential_stub

                    trend_ev = await fetch_trend_evidence(
                        title=translated_title or title,
                        category=category.value,
                    )
                    
                    from app.services.summarization.summary_flash_service import generate_summary_flash
                    from app.services.automation.topic_post_scan import (
                        apply_scan_to_source,
                        stamp_scan_on_topic,
                    )

                    scan = apply_scan_to_source(
                        source_info,
                        fallback_text=content_text or description or title,
                    )
                    from app.services.automation.topic_publish_gate import rejection

                    gate_body = (
                        source_info.get("original_content")
                        or scan.get("content_clean")
                        or ""
                    )
                    gate_reason = await rejection(
                        url=link,
                        body=gate_body,
                        images=all_images,
                        paywall_declared=bool(article_info.get("paywall_declared")),
                    )
                    if gate_reason:
                        logger.info(
                            f"TOPIC_PUBLISH_GATE skip {gate_reason}: {title[:80]}"
                        )
                        continue
                    flash_input = (
                        scan.get("content_clean")
                        or source_info.get("original_content")
                        or content_text
                        or description
                        or title
                    )
                    summary_flash = await generate_summary_flash(
                        title=title,
                        raw_text=flash_input,
                    )

                    # 構建 topic（舊格式，向後兼容）
                    topic = {
                        "title": translated_title,
                        "category": category.value,
                        "source": source_name,
                        "source_name": source_name,
                        "description": summary_flash or description,
                        "summary_flash": summary_flash,
                        "sources": [source_info],
                        "role": role_name,
                        "score": score_result["score"],
                        "score_breakdown": score_result["score_breakdown"],
                        # Phase 6: 新增欄位
                        "hashtags": hashtags,
                        "preview_images_v2": preview_images,  # 帶有 photo_id 的完整結構
                        # Phase 7: 多語言支援
                        "display_language": display_language,
                        "original_title": title,
                    }
                    apply_trend_gate(topic, trend_ev)
                    topic["posting_potential"] = posting_potential_stub(
                        score_result["score"],
                        has_trend_evidence=bool(topic.get("trend_claim_allowed")),
                    )
                    stamp_scan_on_topic(topic, scan)
                    from app.utils.topic_pipeline import stamp_pipeline_fields
                    stamp_pipeline_fields(topic)
                    
                    # Phase 6: 雙寫機制
                    if self.enable_dual_write and self.dual_write_service:
                        try:
                            article = self._build_article_from_topic(
                                topic=topic,
                                entry=entry,
                                preview_images=preview_images,
                                hashtags=hashtags,
                                category=category,
                                link=link,
                                source_name=source_name,
                                role_name=role_name
                            )
                            
                            article_doc, topic_doc = await self.dual_write_service.write_article(
                                article,
                                write_to_topics=False  # 稍後手動寫入 topic
                            )
                            
                            if article_doc:
                                topic["article_id"] = article_doc.get("article_id")
                                logger.debug(f"✅ 雙寫成功: {article_doc.get('article_id')}")
                        except Exception as e:
                            logger.warning(f"雙寫失敗，繼續使用舊格式: {e}")
                    
                    topics.append(topic)
                    if enforce and used_sources is not None and source_name:
                        used_sources.add(source_name)
                    logger.info(f"✅ 收集主題: {translated_title[:30]}... (score: {score_result['score']:.2f}, lang: {display_language}, hashtags: {len(hashtags)})")
                
                # 健康監控：記錄成功
                try:
                    await self.health_service.record_fetch_result(
                        feed_url=feed_url,
                        source_name=source_name,
                        success=True
                    )
                except Exception as e:
                    logger.debug(f"記錄成功狀態失敗: {e}")
                
            except httpx.TimeoutException:
                logger.warning(f"⏱️ {source_name} 請求超時")
                try:
                    await self.health_service.record_fetch_result(
                        feed_url=feed_url,
                        source_name=source_name,
                        success=False,
                        error="TimeoutException"
                    )
                except Exception:
                    pass
                continue
            except Exception as e:
                logger.warning(f"❌ 無法從 {source_name} 收集主題: {e}")
                try:
                    await self.health_service.record_fetch_result(
                        feed_url=feed_url,
                        source_name=source_name,
                        success=False,
                        error=str(e)
                    )
                except Exception:
                    pass
                continue
        
        from app.services.automation.topic_visible_floor import apply_visible_floor
        apply_visible_floor(topics)
        return topics
    
    def _build_article_from_topic(
        self,
        topic: Dict[str, Any],
        entry: Dict[str, Any],
        preview_images: List[Dict[str, Any]],
        hashtags: List[str],
        category: Category,
        link: str,
        source_name: str,
        role_name: str
    ) -> Article:
        """
        從 topic 數據構建 Article 模型
        
        Phase 6: 用於雙寫機制
        """
        # 構建 ImagePreview 列表
        image_previews = []
        for img in preview_images:
            image_previews.append(ImagePreview(
                photo_id=img.get("photo_id", ""),
                url=img.get("url", ""),
                caption=img.get("caption"),
                width=img.get("width"),
                height=img.get("height")
            ))
        
        # 確定 ArticleCategory
        article_category = ArticleCategory.FASHION
        if category == Category.FOOD:
            article_category = ArticleCategory.FOOD
        elif category == Category.TREND:
            article_category = ArticleCategory.TREND
        
        # 構建 Article
        article = Article(
            title=topic.get("title", ""),
            original_title=entry.get("title", ""),
            description=topic.get("description"),
            link=link,
            category=article_category,
            source=source_name,
            source_info=ArticleSourceInfo(
                type="rss",
                name=source_name,
                url=link,
                role=role_name,
                fetched_at=datetime.utcnow()
            ),
            hashtags=hashtags,
            images=ArticleImages(preview=image_previews, matched=[]),
            score=topic.get("score", 0.0),
        )
        
        return article
    
    async def _collect_from_rss_legacy(
        self,
        category: Category,
        count: int
    ) -> List[Dict[str, Any]]:
        """舊版 RSS 收集方式（備用）"""
        topics = []
        feeds = get_all_feeds_for_category(category)
        
        from app.utils.article_extractor import ArticleExtractor
        extractor = ArticleExtractor()
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            for source_name, feed_url, source_weight in feeds:
                if len(topics) >= count:
                    break
                
                try:
                    response = await client.get(feed_url)
                    feed = feedparser.parse(response.text)
                    
                    for entry in feed.entries[:count * 8]:
                        if len(topics) >= count:
                            break
                        
                        title = entry.get("title", "")
                        link = entry.get("link", "")
                        
                        if category == Category.TREND and self._is_deal_or_coupon_article(title, link):
                            continue
                        
                        if title:
                            keywords = self._extract_keywords(title, category)
                            translated_title, description = await self._translate_title(title, category, "zh-TW")
                            content_text = ""
                            if entry.get("content"):
                                content_text = entry["content"][0].get("value", "") if isinstance(entry.get("content"), list) else ""
                            elif entry.get("summary"):
                                content_text = entry.get("summary", "")

                            from app.utils.article_body_resolve import resolve_article_body

                            article_info = await resolve_article_body(
                                extractor, link, rss_html=content_text
                            )
                            
                            source_info = {
                                "type": "rss",
                                "name": feed.feed.get("title", source_name),
                                "url": link,
                                "title": translated_title,
                                "original_title": title,
                                "fetched_at": datetime.utcnow(),
                                "verified": True,
                                "keywords": keywords,
                            }
                            
                            if article_info.get("success"):
                                source_info["images"] = article_info.get("images", [])
                                from app.utils.article_extract_quality import body_is_storable

                                body = article_info.get("original_content") or ""
                                if body_is_storable(body):
                                    source_info["original_content"] = body
                                source_info["language"] = article_info.get("language")
                                style_info = article_info.get("style")
                                if style_info:
                                    source_info["style"] = style_info if isinstance(style_info, dict) else style_info
                            
                            from app.services.summarization.summary_flash_service import (
                                generate_summary_flash,
                            )
                            from app.services.automation.topic_post_scan import (
                                apply_scan_to_source,
                                stamp_scan_on_topic,
                            )

                            scan = apply_scan_to_source(
                                source_info,
                                fallback_text=content_text or description or title,
                            )
                            from app.services.automation.topic_publish_gate import rejection

                            legacy_images = source_info.get("images") or []
                            gate_body = (
                                source_info.get("original_content")
                                or scan.get("content_clean")
                                or ""
                            )
                            gate_reason = await rejection(
                                url=link,
                                body=gate_body,
                                images=legacy_images,
                                paywall_declared=bool(
                                    article_info.get("paywall_declared")
                                ),
                            )
                            if gate_reason:
                                logger.info(
                                    f"TOPIC_PUBLISH_GATE skip {gate_reason}: {title[:80]}"
                                )
                                continue
                            flash_input = (
                                scan.get("content_clean")
                                or source_info.get("original_content")
                                or description
                                or title
                            )
                            summary_flash = await generate_summary_flash(
                                title=title, raw_text=flash_input
                            )
                            topic = {
                                "title": translated_title,
                                "category": category.value,
                                "source": source_name,
                                "source_name": source_name,
                                "description": summary_flash or description,
                                "summary_flash": summary_flash,
                                "sources": [source_info],
                                "display_language": "zh-TW",
                                "original_title": title,
                            }
                            stamp_scan_on_topic(topic, scan)
                            topics.append(topic)
                            
                except Exception as e:
                    logger.warning(f"無法從 RSS {feed_url} 收集主題: {e}")
                    continue
        
        from app.services.automation.topic_visible_floor import apply_visible_floor
        apply_visible_floor(topics)
        return topics
    
    def _is_deal_or_coupon_article(self, title: str, link: str) -> bool:
        """檢查文章是否為優惠券/折扣相關內容 - v3 更精確的過濾"""
        coupon_patterns = [
            ("coupon", "code"),
            ("promo", "code"),
            ("discount", "code"),
            ("% off", ""),
            ("$", "off"),
        ]
        
        definite_coupon_keywords = [
            "coupon code", "promo code", "discount code", "voucher",
            "clearance sale", "flash sale", "black friday", "cyber monday",
            "prime day", "best price", "lowest price", "price drop",
        ]
        
        url_coupon_paths = [
            "/deals/", "/coupons/", "/offers/", "/sales/", "/shopping/", "/promo/"
        ]
        
        title_lower = title.lower()
        link_lower = link.lower()
        
        for path in url_coupon_paths:
            if path in link_lower:
                return True
        
        for keyword in definite_coupon_keywords:
            if keyword in title_lower:
                return True
        
        for pattern in coupon_patterns:
            if all(p in title_lower for p in pattern if p):
                return True
        
        return False
    
    async def _generate_from_keywords(
        self,
        category: Category,
        count: int
    ) -> List[Dict[str, Any]]:
        """從備用關鍵字生成主題（使用 AI 生成中文標題）"""
        from app.utils.cost_controls import ai_topic_fallback_enabled
        if not ai_topic_fallback_enabled():
            return []

        topics = []
        keywords = self.fallback_keywords.get(category, [])
        
        try:
            from app.services.ai.ai_service_factory import AIServiceFactory
            from app.config import settings
            from app.prompts.title_prompt import build_title_prompt
            
            ai_service = AIServiceFactory.get_service(settings.AI_SERVICE)
            
            for keyword in keywords[:count]:
                try:
                    prompt = build_title_prompt(category, keyword=keyword)
                    ai_response = await ai_service._call_api(prompt)
                    
                    title = None
                    description = None
                    
                    lines = ai_response.strip().split('\n')
                    for line in lines:
                        line = line.strip()
                        if line.startswith('標題：') or line.startswith('标题：'):
                            title = line.replace('標題：', '').replace('标题：', '').strip().strip('"').strip("'")
                        elif line.startswith('摘要：') or line.startswith('摘要：'):
                            description = line.replace('摘要：', '').replace('摘要：', '').strip().strip('"').strip("'")
                    
                    if not title:
                        title = lines[0].strip().strip('"').strip("'")
                        if len(lines) > 1:
                            description = lines[1].strip().strip('"').strip("'")
                    
                    if not title:
                        title = ai_response.strip().strip('"').strip("'").split('\n')[0]
                    
                    if not title or len(title) < 3:
                        title = keyword
                    
                    topic = {
                        "title": title,
                        "category": category.value,
                        "source": "AI Generated",
                        "source_name": "AI Generated",
                        "description": description,
                        "sources": [
                            {
                                "type": "ai",
                                "name": "AI Generated Topic",
                                "url": "",
                                "title": title,
                                "fetched_at": datetime.utcnow(),
                                "verified": False,
                                "keywords": [keyword],
                            }
                        ],
                    }
                    topics.append(topic)
                except Exception as e:
                    logger.warning(f"使用 AI 生成標題失敗，使用關鍵字作為標題: {e}")
                    topic = {
                        "title": keyword,
                        "category": category.value,
                        "source": "AI Generated",
                        "source_name": "AI Generated",
                        "description": None,
                        "sources": [
                            {
                                "type": "ai",
                                "name": "AI Generated Topic",
                                "url": "",
                                "title": keyword,
                                "fetched_at": datetime.utcnow(),
                                "verified": False,
                                "keywords": [keyword],
                            }
                        ],
                    }
                    topics.append(topic)
        except Exception as e:
            logger.warning(f"無法使用 AI 生成標題，使用關鍵字作為標題: {e}")
            for keyword in keywords[:count]:
                topic = {
                    "title": keyword,
                    "category": category.value,
                    "source": "AI Generated",
                    "source_name": "AI Generated",
                    "description": None,
                    "sources": [
                        {
                            "type": "ai",
                            "name": "AI Generated Topic",
                            "url": "",
                            "title": keyword,
                            "fetched_at": datetime.utcnow(),
                            "verified": False,
                            "keywords": [keyword],
                        }
                    ],
                }
                topics.append(topic)
        
        return topics
    
    async def _translate_title_to_chinese(
        self,
        english_title: str,
        category: Category
    ) -> tuple[str, Optional[str]]:
        """
        將英文標題翻譯成中文，並生成30字撮要（向後兼容）
        
        Returns:
            (chinese_title, description) 元組
        """
        return await self._translate_title(english_title, category, "zh-TW")
    
    async def _translate_title(
        self,
        source_title: str,
        category: Category,
        target_language: str = "zh-TW"
    ) -> tuple[str, Optional[str]]:
        """
        將標題翻譯為指定語言，並生成摘要
        
        Args:
            source_title: 原始標題
            category: 主題分類
            target_language: 目標語言（zh-TW/en/ja）
        
        Returns:
            (translated_title, description) 元組
        """
        lang_labels = {
            "zh-TW": "繁體中文",
            "en": "English",
            "ja": "日本語",
        }
        target_lang_label = lang_labels.get(target_language, "繁體中文")
        
        # 如果目標語言是英文，且標題已經是英文，直接返回
        has_english = any(c.isalpha() and ord(c) < 128 for c in source_title)
        has_cjk = any(ord(c) > 0x3000 for c in source_title)
        
        if target_language == "en" and has_english and not has_cjk:
            return source_title, None
        
        # 如果目標語言是中文且標題已經是中文，直接返回
        if target_language == "zh-TW" and has_cjk and not has_english:
            return source_title, None

        from app.utils.cost_controls import ai_topic_translation_enabled
        if not ai_topic_translation_enabled():
            logger.debug("AI 標題翻譯已關閉，使用 RSS 原文: %s", source_title[:40])
            return source_title, None
        
        try:
            from app.services.ai.ai_service_factory import AIServiceFactory
            from app.config import settings
            
            ai_service = AIServiceFactory.get_service(settings.AI_SERVICE)
            
            # 根據目標語言構建翻譯 prompt
            if target_language == "zh-TW":
                # 使用原有的中文翻譯 prompt
                from app.prompts.title_prompt import build_title_prompt
                prompt = build_title_prompt(category, english_title=source_title)
            else:
                # 為其他語言構建翻譯 prompt
                prompt = self._build_translation_prompt(source_title, category, target_language, target_lang_label)
            
            ai_response = await ai_service._call_api(prompt)
            
            title = None
            description = None
            
            lines = ai_response.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line.startswith('標題：') or line.startswith('标题：') or line.startswith('Title:') or line.startswith('タイトル：'):
                    title = line.split('：', 1)[-1].split(':', 1)[-1].strip().strip('"').strip("'")
                elif line.startswith('摘要：') or line.startswith('Summary:') or line.startswith('要約：'):
                    description = line.split('：', 1)[-1].split(':', 1)[-1].strip().strip('"').strip("'")
            
            if not title:
                title = lines[0].strip().strip('"').strip("'")
                if len(lines) > 1:
                    description = lines[1].strip().strip('"').strip("'")
            
            if not title:
                title = ai_response.strip().strip('"').strip("'").split('\n')[0]
            
            title = title.strip().strip('"').strip("'").strip()
            if description:
                description = description.strip().strip('"').strip("'").strip()
            
            if title and len(title) > 3:
                return title, description
        except Exception as e:
            logger.warning(f"翻譯標題失敗 (target={target_language}): {e}，使用原始標題")
        
        return source_title, None
    
    def _build_translation_prompt(
        self,
        source_title: str,
        category: Category,
        target_language: str,
        target_lang_label: str
    ) -> str:
        """構建多語言翻譯 prompt"""
        category_map = {
            "fashion": "Fashion/時尚",
            "food": "Food/美食",
            "trend": "Trend/趨勢"
        }
        cat_label = category_map.get(category.value, category.value)
        
        return f"""請將以下標題翻譯為{target_lang_label}，並生成一個約30字的{target_lang_label}摘要。

原始標題：{source_title}
分類：{cat_label}

請使用以下格式回答（每行一項）：
標題：（翻譯後的標題）
摘要：（約30字的摘要）

要求：
1. 標題必須為{target_lang_label}
2. 翻譯要自然流暢，符合{target_lang_label}的表達習慣
3. 保持原始標題的核心含義
4. 摘要要簡潔有力，吸引讀者

請直接輸出，不要添加任何多餘的說明。"""
    
    def _extract_keywords(
        self,
        text: str,
        category: Category
    ) -> List[str]:
        """從文本中提取關鍵字"""
        keywords = []
        
        words = text.split()
        
        if category == Category.FASHION:
            fashion_keywords = ["時尚", "潮流", "風格", "設計", "服裝", "fashion", "style", "trend"]
            keywords.extend([w for w in words if any(kw in w.lower() for kw in fashion_keywords)])
        elif category == Category.FOOD:
            food_keywords = ["美食", "餐廳", "料理", "小吃", "food", "restaurant", "recipe"]
            keywords.extend([w for w in words if any(kw in w.lower() for kw in food_keywords)])
        elif category == Category.TREND:
            trend_keywords = ["趨勢", "發展", "創新", "技術", "tech", "innovation", "ai"]
            keywords.extend([w for w in words if any(kw in w.lower() for kw in trend_keywords)])
        
        return list(set(keywords))[:5]
