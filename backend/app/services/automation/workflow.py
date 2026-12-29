"""
自動化工作流服務
處理主題生成後的完整流程：內容生成 → 圖片搜尋 → 準備發布
"""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from app.services.repositories.topic_repository import TopicRepository
from app.services.repositories.content_repository import ContentRepository
from app.services.repositories.image_repository import ImageRepository
from app.services.ai.ai_service_factory import AIServiceFactory
from app.services.images.image_service import ImageService
from app.config import settings
from app.models.topic import Status
from app.utils.error_reporter import ErrorReporter, ErrorType
from app.utils.retry_wrapper import retry_with_backoff, RetryConfig
from app.utils.i18n import get_error_message

logger = logging.getLogger(__name__)


class AutomationWorkflow:
    """自動化工作流"""
    
    def __init__(self):
        try:
            logger.info("開始初始化 AutomationWorkflow...")
            logger.info("初始化 TopicRepository...")
            self.topic_repo = TopicRepository()
            logger.info("初始化 ContentRepository...")
            self.content_repo = ContentRepository()
            logger.info("初始化 ImageRepository...")
            self.image_repo = ImageRepository()
            # 不再在初始化時固定 AI Service，改為動態獲取
            logger.info("初始化 ImageService...")
            self.image_service = ImageService()
            logger.info("AutomationWorkflow 初始化完成")
        except Exception as e:
            import traceback
            logger.error(f"AutomationWorkflow 初始化過程中發生錯誤: {e}")
            logger.error(f"錯誤類型: {type(e).__name__}")
            logger.error(f"完整錯誤堆疊:\n{traceback.format_exc()}")
            raise
    
    def _get_ai_service(self):
        """
        動態獲取 AI Service（每次調用時獲取最新配置）
        這樣可以支援動態切換 AI Service，無需重啟服務
        
        Returns:
            AI 服務實例
        """
        return AIServiceFactory.get_service(settings.AI_SERVICE)
    
    async def process_topic(
        self,
        topic_id: str,
        auto_generate_content: bool = True,
        auto_search_images: bool = True,
        image_count: int = 3,
        language: str = "zh-TW"
    ) -> Dict[str, Any]:
        """
        處理主題的完整工作流
        
        Args:
            topic_id: 主題 ID
            auto_generate_content: 是否自動生成內容
            auto_search_images: 是否自動搜尋圖片
            image_count: 需要搜尋的圖片數量
            
        Returns:
            處理結果
        """
        result = {
            "topic_id": topic_id,
            "content_generated": False,
            "images_added": 0,
            "errors": [],
        }
        
        try:
            # 1. 取得主題
            topic = await self.topic_repo.get_topic_by_id(topic_id)
            if not topic:
                raise ValueError(f"主題不存在: {topic_id}")
            
            # 2. 生成內容（使用結構化錯誤回報）
            if auto_generate_content:
                try:
                    await self._generate_content(topic, target_language=language)
                    result["content_generated"] = True
                except ValueError as e:
                    # 配置錯誤（如 API Key 未設定）
                    if "API Key 未設定" in str(e) or "未設定" in str(e):
                        error = ErrorReporter.create_configuration_error(
                            message=f"AI 服務配置錯誤: {e}",
                            service=settings.AI_SERVICE,
                            missing_key=f"{settings.AI_SERVICE.upper()}_API_KEY"
                        )
                    else:
                        error = ErrorReporter.create_generation_error(
                            message=f"生成內容失敗: {e}",
                            service=settings.AI_SERVICE
                        )
                    ErrorReporter.log_error(error, {"topic_id": topic_id})
                    result["errors"].append(error)
                except Exception as e:
                    error = ErrorReporter.create_generation_error(
                        message=f"生成內容失敗: {e}",
                        service=settings.AI_SERVICE
                    )
                    ErrorReporter.log_error(error, {"topic_id": topic_id})
                    result["errors"].append(error)
            
            # 3. 搜尋並添加圖片（使用結構化錯誤回報）
            if auto_search_images:
                try:
                    images_added = await self._search_and_add_images(
                        topic,
                        image_count
                    )
                    result["images_added"] = images_added
                except ValueError as e:
                    # 配置錯誤（所有圖片服務 API Key 都未設定）
                    if "沒有可用的圖片服務" in str(e) or "API Key 都未設定" in str(e):
                        error = ErrorReporter.create_configuration_error(
                            message=get_error_message("workflow.image_api_keys_not_set", language),
                            service="image_service",
                            missing_key="UNSPLASH_ACCESS_KEY, PEXELS_API_KEY, PIXABAY_API_KEY"
                        )
                    else:
                        error = ErrorReporter.create_generation_error(
                            message=f"搜尋圖片失敗: {e}",
                            service="image_service"
                        )
                    ErrorReporter.log_error(error, {"topic_id": topic_id})
                    result["errors"].append(error)
                except Exception as e:
                    error = ErrorReporter.create_generation_error(
                        message=f"搜尋圖片失敗: {e}",
                        service="image_service"
                    )
                    ErrorReporter.log_error(error, {"topic_id": topic_id})
                    result["errors"].append(error)
            
            logger.info(f"主題 {topic_id} 處理完成: {result}")
            return result
            
        except Exception as e:
            error_msg = f"處理主題失敗: {e}"
            logger.error(error_msg)
            result["errors"].append(error_msg)
            return result
    
    @retry_with_backoff(
        config=RetryConfig(max_attempts=3, initial_delay=1.0, max_delay=10.0),
        service_name="AI_Service"
    )
    async def _generate_content(self, topic: Dict[str, Any], target_language: str = "zh-TW") -> None:
        """生成內容（帶重試機制，支援多語言）"""
        topic_id = topic["id"]
        topic_title = topic["title"]
        topic_category = topic["category"]
        
        keywords = []
        source_urls = []
        for source in topic.get("sources", []):
            if "keywords" in source:
                keywords.extend(source["keywords"])
            if "url" in source:
                source_urls.append(source["url"])

        summary_flash = (topic.get("summary_flash") or "").strip()
        if not summary_flash:
            logger.warning("topic %s 無 summary_flash，跳過自動產文", topic_id)
            return

        from app.config import settings
        pro_model = getattr(settings, "DEEPSEEK_MODEL_PRO", "deepseek-v4-pro")
        ai_service = self._get_ai_service()

        from app.prompts.article_prompt import build_article_prompt
        article_prompt = build_article_prompt(
            topic_title=topic_title,
            topic_category=topic_category,
            keywords=keywords,
            target_length=500,
            summary_flash=summary_flash,
            source_urls=source_urls,
            target_language=target_language,
        )
        article = await ai_service._call_api(article_prompt, model=pro_model)
        script = await ai_service.generate_script(
            topic_title=topic_title,
            topic_category=topic_category,
            keywords=keywords,
            duration=30
        )
        result = {
            "article": article,
            "script": script
        }
        
        # 提取來源圖片
        source_images = []
        for source in topic.get("sources", []):
            if "images" in source and source["images"]:
                source_images.extend(source["images"])
        
        # 計算字數和時長
        word_count = len(result["article"] or "") + len(result["script"] or "")
        estimated_duration = word_count // 17  # 假設每 17 字 = 1 秒
        
        # 檢查是否已存在內容
        existing_content = await self.content_repo.get_content_by_topic_id(topic_id)
        
        now = datetime.utcnow()
        
        if existing_content:
            # 更新現有內容
            content_id = existing_content["id"]
            update_data = {
                "article": result["article"],
                "script": result["script"],
                "word_count": word_count,
                "estimated_duration": estimated_duration,
                "model_used": getattr(ai_service, 'model_name', 'unknown'),
                "prompt_version": "v2.0",
                "version": existing_content.get("version", 0) + 1,
                "updated_at": now,
                "source_urls": source_urls,
                "source_images": source_images
            }
            await self.content_repo.update_content(content_id, update_data)
        else:
            # 建立新內容
            content_data = {
                "id": topic_id,
                "topic_id": topic_id,
                "article": result["article"],
                "script": result["script"],
                "word_count": word_count,
                "estimated_duration": estimated_duration,
                "model_used": getattr(ai_service, 'model_name', 'unknown'),
                "prompt_version": "v2.0",
                "version": 1,
                "generated_at": now,
                "updated_at": now,
                "source_urls": source_urls,
                "source_images": source_images
            }
            await self.content_repo.create_content(content_data)
        
        logger.info(f"主題 {topic_id} 內容生成完成")
    
    async def _search_and_add_images(
        self,
        topic: Dict[str, Any],
        count: int
    ) -> int:
        """搜尋並添加圖片（改進版：先保存原文圖片，再搜尋匹配圖片）"""
        topic_id = topic["id"]
        topic_title = topic["title"]
        added_count = 0
        
        # 1. 先保存原文圖片（image_type=source）
        from app.models.image import ImageSource, ImageType
        source_images = []
        for source in topic.get("sources", []):
            if "images" in source and source["images"]:
                source_images.extend(source["images"])
        
        from app.services.images.source_photo_clean import (
            JPEG_FEATURED_CAP,
            PHOTO_POOL_CAP,
            SOURCE_URL_CAP,
            unique_photo_urls,
        )

        source_images = unique_photo_urls(source_images, cap=SOURCE_URL_CAP)[:PHOTO_POOL_CAP]
        if source_images:
            existing_images = await self.image_repo.get_images_by_topic_id(topic_id)
            max_order = max([img.get("order", 0) for img in existing_images]) if existing_images else -1
            from app.services.images.source_photo_clean import photo_identity

            existing_keys = {
                photo_identity(str(row.get("url") or ""))
                for row in existing_images
                if photo_identity(str(row.get("url") or ""))
            }
            
            for idx, img_url in enumerate(source_images):
                from app.services.images.jpeg_store import http_image_url, persist_source_jpeg

                url = http_image_url(img_url)
                key = photo_identity(url or str(img_url or ""))
                if key and key in existing_keys:
                    continue
                try:
                    image_data = {
                        "id": f"{topic_id}_source_{idx}",
                        "topic_id": topic_id,
                        "url": url or (img_url if isinstance(img_url, str) else ""),
                        "source": ImageSource.SOURCE_ARTICLE.value,
                        "image_type": ImageType.SOURCE.value,
                        "photographer": "",
                        "photographer_url": "",
                        "license": "Source Article",
                        "keywords": [],
                        "order": max_order + idx + 1,
                        "width": None,
                        "height": None,
                    }
                    await self.image_repo.create_image(image_data)
                    added_count += 1
                    if key:
                        existing_keys.add(key)
                    logger.info(f"保存原文圖片: {img_url}")
                except Exception as e:
                    logger.warning(f"保存原文圖片失敗 {img_url}: {e}")
                if url and idx < JPEG_FEATURED_CAP:
                    await persist_source_jpeg(f"{topic_id}_source_{idx}", url)
        
        # 2. 基於原文內容搜尋匹配圖片（image_type=matched）
        # 優先使用原文內容，如果沒有則使用生成的中文內容
        search_text = ""
        keywords_list = []
        
        # 2.1 優先從原文內容提取關鍵字
        for source in topic.get("sources", []):
            if source.get("original_content"):
                search_text = source["original_content"][:1000]  # 使用原文內容
                keywords_list = self._extract_keywords_from_text(search_text)
                break
        
        # 2.2 如果沒有原文內容，從生成的中文內容提取
        if not search_text:
            content = await self.content_repo.get_content_by_topic_id(topic_id)
            if content:
                article = content.get("article", "")
                script = content.get("script", "")
                if article:
                    search_text = article[:1000]
                    keywords_list = self._extract_keywords_from_text(search_text)
                elif script:
                    search_text = script[:1000]
                    keywords_list = self._extract_keywords_from_text(search_text)
        
        # 2.3 如果還是沒有，使用主題關鍵字
        if not keywords_list:
            for source in topic.get("sources", []):
                if "keywords" in source:
                    keywords_list.extend(source["keywords"])
        
        # 2.4 如果還是沒有關鍵字，使用原文標題
        if not keywords_list:
            keywords_list = [topic.get("original_title") or topic_title]
        
        # 3. 組合關鍵字用於搜尋（使用前3個關鍵字）
        search_keywords = " ".join(keywords_list[:3]) if keywords_list else (
            topic.get("original_title") or topic_title
        )
        
        from app.services.images.match_facts import PHOTO_POOL_CAP as POOL_CAP
        from app.services.images.source_photo_clean import unique_image_docs

        existing_now = await self.image_repo.get_images_by_topic_id(topic_id)
        unique_now = unique_image_docs(existing_now, cap=POOL_CAP)
        if len(unique_now) >= POOL_CAP:
            logger.info(f"主題 {topic_id} 圖池已滿，跳過補搜")
            return added_count

        try:
            need = max(1, POOL_CAP - len(unique_now))
            images = await self._search_images_with_retry(
                search_keywords,
                need
            )
            
            # 添加圖片到主題（標記為 matched）
            from app.models.image import ImageType
            existing_images = await self.image_repo.get_images_by_topic_id(topic_id)
            max_order = max([img.get("order", 0) for img in existing_images]) if existing_images else -1
            
            from app.services.images.source_photo_clean import photo_identity

            existing_keys = {
                photo_identity(str(row.get("url") or ""))
                for row in existing_now
                if photo_identity(str(row.get("url") or ""))
            }
            for idx, img in enumerate(images):
                if len(unique_now) >= POOL_CAP:
                    break
                key = photo_identity(str(img.get("url") or ""))
                if key and key in existing_keys:
                    continue
                try:
                    img["image_type"] = ImageType.MATCHED.value
                    img["order"] = max_order + idx + 1
                    await self.image_repo.create_image(img)
                    from app.services.images.jpeg_store import persist_source_jpeg
                    from app.services.images.match_facts import FEATURED_CAP

                    if len(unique_image_docs(existing_now, cap=FEATURED_CAP)) < FEATURED_CAP:
                        await persist_source_jpeg(img.get("id") or "", img.get("url") or "")
                    existing_now = existing_now + [img]
                    unique_now = unique_image_docs(existing_now, cap=POOL_CAP)
                    if key:
                        existing_keys.add(key)
                    added_count += 1
                except Exception as e:
                    logger.warning(f"添加匹配圖片失敗: {e}")
                    continue
            
            logger.info(f"主題 {topic_id} 添加了 {added_count} 張圖片")
            
            # ✅ 更新主題文檔的 preview_images 字段
            if added_count > 0:
                try:
                    # 獲取所有已添加的圖片 URL
                    added_images = await self.image_repo.get_images_by_topic_id(topic_id)
                    from app.services.images.source_photo_clean import unique_photo_urls

                    image_urls = unique_photo_urls(
                        [img.get("url") for img in added_images if img.get("url")],
                        cap=4,
                    )
                    
                    if image_urls:
                        # 更新主題文檔的 preview_images 字段
                        await self.topic_repo.update_topic(
                            topic_id,
                            {"preview_images": image_urls}
                        )
                        logger.info(f"✅ 已更新主題 {topic_id} 的 preview_images 字段，共 {len(image_urls)} 張圖片")
                except Exception as e:
                    logger.error(f"❌ 更新主題 preview_images 失敗: {e}", exc_info=True)
                    # 不影響主流程，只記錄錯誤
            
            return added_count
            
        except Exception as e:
            logger.error(f"搜尋圖片失敗: {e}")
            return 0
    
    def _extract_keywords_from_text(self, text: str) -> List[str]:
        """從文本中提取關鍵字（簡單實現）"""
        import re
        
        # 移除標點符號和特殊字符
        text = re.sub(r'[^\w\s]', ' ', text)
        
        # 分割成詞
        words = text.split()
        
        # 過濾掉太短的詞（少於2個字符）
        keywords = [w for w in words if len(w) >= 2]
        
        # 去重並限制數量
        return list(set(keywords))[:5]
    
    @retry_with_backoff(
        config=RetryConfig(max_attempts=3, initial_delay=1.0, max_delay=10.0),
        service_name="Image_Service"
    )
    async def _search_images_with_retry(
        self,
        keywords: str,
        limit: int
    ) -> list:
        """搜尋圖片（帶重試機制）"""
        return await self.image_service.search_images(
            keywords=keywords,
            source=None,  # 自動選擇
            page=1,
            limit=limit,
            use_fallback=True
        )

