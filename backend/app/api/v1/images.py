"""
Images API 端點
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path, Body, status
from fastapi.responses import StreamingResponse, Response
import httpx
from urllib.parse import urlparse
from app.schemas.image import (
    ImageCreate,
    ImageUpdate,
    ImageResponse,
    ImageListResponse,
    ImageSearchResponse,
    ImageReorderRequest,
)
from app.services.repositories.image_repository import ImageRepository
from app.services.repositories.topic_repository import TopicRepository
from app.models.image import ImageSource
from app.utils.i18n import get_error_message, get_user_language
from fastapi import Request
from app.config import settings
from app.middleware.jwt_auth import get_current_user
from app.services.credit_ledger_service import InsufficientCreditsError
from app.services.title_image_charge import TITLE_IMAGE_DOWNLOAD_COST, charge_title_image_download
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/images", tags=["images"])

# Repository 實例
image_repo = ImageRepository()
topic_repo = TopicRepository()

# 允許的域名白名單（可選，用於安全控制）
ALLOWED_DOMAINS = None  # 如果設為 None，則允許所有域名


def is_allowed_domain(url: str) -> bool:
    """
    檢查 URL 是否在允許的域名白名單中
    
    Args:
        url: 要檢查的 URL
        
    Returns:
        True 如果允許，False 否則
    """
    if ALLOWED_DOMAINS is None:
        return True  # 如果未設定白名單，允許所有域名
    
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        # 移除端口號
        if ':' in domain:
            domain = domain.split(':')[0]
        
        return domain in ALLOWED_DOMAINS
    except Exception as e:
        logger.warning(f"解析 URL 域名失敗: {url}, 錯誤: {e}")
        return False


def _convert_to_response(image_doc: dict) -> ImageResponse:
    """將 MongoDB 文檔轉換為 ImageResponse"""
    from datetime import datetime
    
    # 保存 _id（如果需要）
    mongo_id = image_doc.pop("_id", None)
    
    # 確保 id 欄位存在（如果沒有，使用 MongoDB 的 _id）
    if "id" not in image_doc:
        if mongo_id:
            image_doc["id"] = str(mongo_id)
        else:
            raise ValueError("Image document must have either 'id' or '_id' field")
    
    # 確保所有必需欄位都存在
    if "keywords" not in image_doc or image_doc["keywords"] is None:
        image_doc["keywords"] = []
    
    if "order" not in image_doc:
        image_doc["order"] = 0
    
    if "license" not in image_doc or not image_doc.get("license"):
        image_doc["license"] = "Unknown"
    
    if "fetched_at" not in image_doc:
        image_doc["fetched_at"] = datetime.utcnow()
    
    # 確保 source 是正確的類型
    if isinstance(image_doc.get("source"), str):
        from app.models.image import ImageSource
        try:
            image_doc["source"] = ImageSource(image_doc["source"])
        except:
            logger.warning(f"無法轉換 source: {image_doc.get('source')}")
    
    return ImageResponse(**image_doc)


async def _update_topic_preview_images(topic_id: str):
    """
    更新主題的 preview_images 字段
    
    從資料庫中獲取該主題的所有圖片，取前 FEATURED_CAP 張 URL 更新 preview_images
    如果沒有圖片，則將 preview_images 設為空數組
    """
    try:
        from app.services.images.match_facts import FEATURED_CAP

        # 獲取該主題的所有圖片
        images = await image_repo.get_images_by_topic_id(topic_id)
        
        if images:
            from app.services.images.source_photo_clean import unique_image_docs

            featured = unique_image_docs(images, cap=FEATURED_CAP)
            image_urls = [img.get("url") for img in featured if img.get("url")]
            
            # 更新主題的 preview_images 字段（即使為空數組也要更新）
            await topic_repo.update_topic(
                topic_id,
                {"preview_images": image_urls}
            )
            logger.info(f"✅ 已更新主題 {topic_id} 的 preview_images 字段，共 {len(image_urls)} 張圖片")
        else:
            # 如果沒有圖片，將 preview_images 設為空數組
            await topic_repo.update_topic(
                topic_id,
                {"preview_images": []}
            )
            logger.info(f"✅ 已更新主題 {topic_id} 的 preview_images 字段為空數組")
    except Exception as e:
        logger.error(f"❌ 更新主題 {topic_id} 的 preview_images 失敗: {e}", exc_info=True)
        # 不影響主流程，只記錄錯誤


# 1×1 透明 PNG（上游失敗時仍回 200 image/*，避免 <img> Console Failed to load）
_PROXY_FALLBACK_PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000a49444154789c63000100000500010d0a2db40000000049454e44ae426082"
)


def _proxy_fallback_image(reason: str) -> Response:
    logger.warning(f"圖片代理回退佔位圖: {reason}")
    return Response(
        content=_PROXY_FALLBACK_PNG,
        media_type="image/png",
        headers={
            "Cache-Control": "public, max-age=60",
            "X-Image-Proxy": "fallback",
            "X-Image-Proxy-Reason": reason[:120],
        },
    )


@router.get("/proxy")
async def proxy_image(
    request: Request,
    url: str = Query(..., description="圖片 URL"),
    timeout: Optional[float] = Query(10.0, ge=1.0, le=30.0, description="請求超時時間（秒）")
):
    """
    代理圖片請求，解決 CORS 限制
    
    這個端點會：
    1. 從指定的 URL 抓取圖片
    2. 驗證響應是否為圖片
    3. 返回圖片流給前端
    
    Args:
        url: 要代理的圖片 URL
        timeout: 請求超時時間（秒），預設 10 秒
        
    Returns:
        圖片二進制流
        
    Raises:
        HTTPException: 當請求失敗或響應不是圖片時
    """
    # 驗證 URL 格式
    if not url or not url.startswith(('http://', 'https://')):
        logger.warning(f"無效的 URL 格式: {url}")
        language = get_user_language(request=request)
        raise HTTPException(
            status_code=400,
            detail=get_error_message("image.invalid_url", language)
        )
    
    # 檢查域名白名單（如果已設定）
    if not is_allowed_domain(url):
        logger.warning(f"URL 不在允許的域名白名單中: {url}")
        language = get_user_language(request=request)
        raise HTTPException(
            status_code=403,
            detail=get_error_message("image.domain_not_allowed", language)
        )
    
    logger.info(f"代理圖片請求: {url[:100]}...")  # 只記錄前 100 個字符
    
    try:
        # 使用 httpx 異步客戶端抓取圖片
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            # 設定 User-Agent，避免某些網站拒絕請求
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            
            response = await client.get(url, headers=headers)
            
            # 檢查響應狀態碼
            if response.status_code != 200:
                logger.warning(f"圖片代理請求失敗: status_code={response.status_code}, url={url[:100]}")
                return _proxy_fallback_image(f"upstream_{response.status_code}")
            
            # 驗證 Content-Type
            content_type = response.headers.get("content-type", "").lower()
            if not content_type.startswith("image/"):
                logger.warning(f"響應不是圖片類型: content_type={content_type}, url={url[:100]}")
                return _proxy_fallback_image("invalid_content_type")
            
            # 檢查響應大小（防止過大的文件）
            content_length = response.headers.get("content-length")
            if content_length:
                size_mb = int(content_length) / (1024 * 1024)
                if size_mb > 10:  # 限制 10MB
                    logger.warning(f"圖片文件過大: {size_mb:.2f}MB, url={url[:100]}")
                    return _proxy_fallback_image("file_too_large")
            
            # 返回圖片流
            logger.info(f"✅ 圖片代理成功: content_type={content_type}, size={content_length or 'unknown'}")
            
            return StreamingResponse(
                response.iter_bytes(),
                media_type=content_type,
                headers={
                    "Cache-Control": "public, max-age=3600",  # 快取 1 小時
                    "Content-Disposition": f'inline; filename="image"',
                }
            )
            
    except httpx.TimeoutException:
        logger.error(f"圖片代理請求超時: url={url[:100]}, timeout={timeout}")
        return _proxy_fallback_image("timeout")
    except httpx.RequestError as e:
        logger.error(f"圖片代理請求錯誤: {e}, url={url[:100]}")
        return _proxy_fallback_image("request_error")
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"圖片代理發生未處理異常: url={url[:100]}")
        return _proxy_fallback_image("server_error")


def _jpeg_attachment(image_id: str, data: bytes) -> Response:
    return Response(
        content=data,
        media_type="image/jpeg",
        headers={
            "Content-Disposition": f'attachment; filename="featured-{image_id[-8:]}.jpg"',
            "Cache-Control": "private, max-age=3600",
        },
    )


@router.get("/download-jpeg")
async def download_compressed_jpeg(
    request: Request,
    image_id: str = Query(..., description="圖片 ID"),
):
    """Return a stored ≤200KB JPEG, or compress the source URL once and keep it."""
    try:
        from app.services.images.jpeg_store import (
            load_stored_jpeg,
            save_stored_jpeg,
            split_source_image_id,
            url_from_topic_sources,
        )

        stored = await load_stored_jpeg(image_id)
        if stored:
            return _jpeg_attachment(image_id, stored)
        from app.services.images.jpeg_compress import fetch_and_compress

        doc = await image_repo.get_image_by_id(image_id)
        url = ((doc or {}).get("url") or "").strip()
        if not url:
            parsed = split_source_image_id(image_id)
            topic = await topic_repo.get_topic_by_id(parsed[0]) if parsed else None
            url = url_from_topic_sources(topic or {}, parsed[1]) if parsed and topic else ""
        if not url:
            raise HTTPException(status_code=404, detail="image_not_found")
        data = await fetch_and_compress(url, tag="DOWNLOAD_JPEG")
        await save_stored_jpeg(image_id, data)
        return _jpeg_attachment(image_id, data)
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"download-jpeg bad input id={image_id}: {e}")
        raise HTTPException(status_code=400, detail=str(e) or "bad_image") from e
    except Exception as e:
        logger.warning(f"download-jpeg compress failed id={image_id}: {e}")
        raise HTTPException(status_code=502, detail="compress_failed") from e


@router.post("/title-image")
async def render_title_image(
    image_id: str = Body(..., embed=True),
    heading: str = Body(..., embed=True),
    style: str = Body(..., embed=True),
):
    """Overlay DeepSeek／Post Kit heading on featured photo → ≤200KB JPEG (0 credits)."""
    from app.services.images.jpeg_compress import compress_jpeg_bytes
    from app.services.images.title_image_overlay import render_title_jpeg
    from app.utils.logger import log_cost_event

    text = (heading or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="missing_heading")
    if style not in ("a", "b", "c"):
        raise HTTPException(status_code=400, detail="invalid_style")
    doc = await image_repo.get_image_by_id(image_id)
    if not doc:
        raise HTTPException(status_code=404, detail="image_not_found")
    url = (doc.get("url") or "").strip()
    if not url:
        raise HTTPException(status_code=400, detail="missing_url")
    try:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            res = await client.get(
                url,
                headers={"User-Agent": "Mozilla/5.0 (compatible; AlterEgo/1.0)"},
            )
            res.raise_for_status()
            raw = res.content
        jpeg = render_title_jpeg(raw, text, style)  # type: ignore[arg-type]
        data, _, _ = compress_jpeg_bytes(jpeg)
        log_cost_event(
            "TITLE_IMAGE_RENDER",
            success=True,
            image_id=image_id,
            style=style,
            out_bytes=len(data),
            heading=text[:60],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.warning(f"title-image failed id={image_id}: {e}")
        raise HTTPException(status_code=502, detail="title_image_failed") from e
    return Response(
        content=data,
        media_type="image/jpeg",
        headers={
            "Content-Disposition": f'attachment; filename="title-{image_id[-8:]}.jpg"',
            "Cache-Control": "private, max-age=60",
        },
    )


@router.post("/title-image-download")
async def download_title_image_charge(
    topic_id: Optional[str] = Body(default=None, embed=True),
    current_user: dict = Depends(get_current_user),
):
    """Confirm-download debit. Must stay above POST /{topic_id}."""
    try:
        balance = await charge_title_image_download(current_user["id"], topic_id)
    except InsufficientCreditsError as exc:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="insufficient_credits",
        ) from exc
    return {"balance": balance, "cost": TITLE_IMAGE_DOWNLOAD_COST}


@router.get("/search", response_model=ImageSearchResponse)
async def search_images(
    keywords: str = Query(..., description="搜尋關鍵字"),
    source: Optional[ImageSource] = Query(None, description="圖片來源（可選，預設自動選擇）"),
    page: int = Query(1, ge=1, description="頁碼"),
    limit: int = Query(20, ge=1, le=30, description="每頁數量")
):
    """
    搜尋圖片
    
    支援多個圖片來源（Google Custom Search 優先，Unsplash/Pexels/Pixabay 備援）
    需在 Railway 設定 GOOGLE_API_KEY 與 GOOGLE_SEARCH_ENGINE_ID
    """
    import uuid
    from app.services.images.image_service_manager import ImageServiceManager
    from app.services.images.exceptions import ImageSearchError
    from app.schemas.common import PaginationResponse
    from app.schemas.image import ImageResponse, ImageSearchAttempt
    
    # 生成 trace_id
    trace_id = str(uuid.uuid4())[:8]
    logger.info(f"[{trace_id}] 圖片搜尋請求: keywords='{keywords}', source={source}, page={page}, limit={limit}")
    
    try:
        image_service = ImageServiceManager()
        
        # 搜尋圖片（返回包含 source、items 和 attempts 的字典）
        result = await image_service.search_images(
            keywords=keywords,
            source=source,
            page=page,
            limit=limit,
            trace_id=trace_id
        )
        
        # 轉換為回應格式
        image_responses = []
        for img in result.get("items", []):
            # 確保所有必需欄位都存在
            img_id = img.get("id", "")
            if not img_id:
                img_id = f"temp_{abs(hash(img.get('url', '')))}"
            
            img_source = img.get("source", ImageSource.UNSPLASH.value)
            if isinstance(img_source, str):
                try:
                    img_source = ImageSource(img_source)
                except ValueError:
                    img_source = ImageSource.UNSPLASH
            
            img_license = img.get("license", "")
            if not img_license:
                img_license = "Unknown"
            
            img_keywords = img.get("keywords", [])
            if not img_keywords:
                img_keywords = []
            elif isinstance(img_keywords, str):
                img_keywords = [img_keywords]
            
            image_responses.append(ImageResponse(
                id=img_id,
                topic_id="",  # 搜尋結果沒有 topic_id
                url=img.get("url", ""),
                source=img_source,
                photographer=img.get("photographer"),
                photographer_url=img.get("photographer_url"),
                license=img_license,
                keywords=img_keywords,
                order=0,
                width=img.get("width"),
                height=img.get("height"),
                fetched_at=datetime.utcnow()
            ))
        
        # 轉換 attempts
        attempts = []
        for attempt in result.get("attempts", []):
            attempts.append(ImageSearchAttempt(
                source=attempt.get("source", "unknown"),
                status=attempt.get("status", "unknown"),
                count=attempt.get("count"),
                code=attempt.get("code"),
                message=attempt.get("message"),
                details=attempt.get("details"),
                exception_type=attempt.get("exception_type")
            ))
        
        # 注意：實際 API 可能不提供總數，這裡使用估算
        total = len(image_responses) * page if image_responses else 0
        
        return ImageSearchResponse(
            data=image_responses,
            pagination=PaginationResponse.create(page, limit, total),
            source=result.get("source"),
            attempts=attempts,
            trace_id=trace_id
        )
        
    except ImageSearchError as e:
        logger.warning(f"[{trace_id}] 圖片搜尋錯誤: {e.code} - {e.message}")
        # 返回 200，但包含錯誤資訊
        attempts = [ImageSearchAttempt(
            source=e.source,
            status="error",
            code=e.code,
            message=e.message,
            details=e.details
        )]
        return ImageSearchResponse(
            data=[],
            pagination=PaginationResponse.create(page, limit, 0),
            source=None,
            attempts=attempts,
            trace_id=trace_id
        )
    except ValueError as e:
        logger.warning(f"[{trace_id}] 圖片搜尋參數錯誤: {e}")
        return ImageSearchResponse(
            data=[],
            pagination=PaginationResponse.create(page, limit, 0),
            source=None,
            attempts=[],
            trace_id=trace_id
        )
    except Exception as e:
        logger.exception(f"[{trace_id}] 圖片搜尋發生未處理異常")
        # 即使發生未處理異常，也返回 200 而不是 500，但包含錯誤資訊
        # 這樣前端可以正常顯示錯誤訊息
        error_message = str(e) if getattr(settings, 'DEBUG', False) else "伺服器內部錯誤"
        attempts = [ImageSearchAttempt(
            source="unknown",
            status="exception",
            message=error_message,
            exception_type=type(e).__name__
        )]
        return ImageSearchResponse(
            data=[],
            pagination=PaginationResponse.create(page, limit, 0),
            source=None,
            attempts=attempts,
            trace_id=trace_id
        )


@router.get("/{topic_id}", response_model=ImageListResponse)
async def get_topic_images(topic_id: str = Path(..., description="主題 ID")):
    """
    取得主題圖片列表
    """
    try:
        # 檢查主題是否存在
        topic = await topic_repo.get_topic_by_id(topic_id)
        if not topic:
            raise HTTPException(
                status_code=404,
                detail=get_error_message("image.topic_not_found", get_user_language(user=current_user, request=request))
            )
        
        images = await image_repo.get_images_by_topic_id(topic_id)
        from app.services.images.match_facts import PHOTO_POOL_CAP
        from app.services.images.source_photo_clean import unique_image_docs

        images = unique_image_docs(images, cap=PHOTO_POOL_CAP)
        
        image_responses = []
        for image in images:
            image_responses.append(_convert_to_response(image))
        
        return ImageListResponse(data=image_responses)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"取得圖片列表失敗: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{topic_id}", response_model=ImageResponse)
async def create_image(
    request: Request,
    topic_id: str = Path(..., description="主題 ID"),
    image_data: ImageCreate = ...
):
    """
    新增圖片
    """
    try:
        # 檢查主題是否存在
        topic = await topic_repo.get_topic_by_id(topic_id)
        if not topic:
            raise HTTPException(
                status_code=404,
                detail=get_error_message("image.topic_not_found", get_user_language(request=request))
            )

        from app.services.images.match_facts import featured_slots

        existing = await image_repo.get_images_by_topic_id(topic_id)
        if featured_slots(len(existing)) <= 0:
            raise HTTPException(
                status_code=400,
                detail=get_error_message(
                    "image.featured_full", get_user_language(request=request)
                ),
            )
        
        # 準備圖片資料
        image_dict = image_data.model_dump()
        image_dict["topic_id"] = topic_id
        image_dict["id"] = f"image_{topic_id}_{datetime.utcnow().timestamp()}"
        
        # 建立圖片
        created = await image_repo.create_image(image_dict)
        
        # ✅ 更新主題的 preview_images 字段
        await _update_topic_preview_images(topic_id)
        
        return _convert_to_response(created)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"新增圖片失敗: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{topic_id}/{image_id}", response_model=ImageResponse)
async def update_image(
    topic_id: str = Path(..., description="主題 ID"),
    image_id: str = Path(..., description="圖片 ID"),
    update_data: ImageUpdate = ...
):
    """
    替換圖片
    """
    try:
        # 檢查圖片是否存在
        image = await image_repo.get_image_by_id(image_id)
        if not image or image.get("topic_id") != topic_id:
            raise HTTPException(
                status_code=404,
                detail=get_error_message("image.not_found", get_user_language(user=current_user, request=request))
            )
        
        # 準備更新資料
        update_dict = update_data.model_dump(exclude_unset=True)
        
        # 更新圖片
        updated = await image_repo.update_image(image_id, update_dict)
        if not updated:
            language = get_user_language(request=request)
            raise HTTPException(
                status_code=500,
                detail=get_error_message("image.update_failed", language)
            )
        
        return _convert_to_response(updated)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新圖片失敗: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{topic_id}/{image_id}")
async def delete_image(
    topic_id: str = Path(..., description="主題 ID"),
    image_id: str = Path(..., description="圖片 ID")
):
    """
    刪除圖片
    """
    try:
        # 檢查圖片是否存在
        image = await image_repo.get_image_by_id(image_id)
        if not image or image.get("topic_id") != topic_id:
            raise HTTPException(
                status_code=404,
                detail=get_error_message("image.not_found", get_user_language(user=current_user, request=request))
            )
        
        success = await image_repo.delete_image(image_id)
        if not success:
            language = get_user_language(request=request)
            raise HTTPException(
                status_code=500,
                detail=get_error_message("image.delete_failed", language)
            )
        
        # ✅ 更新主題的 preview_images 字段（刪除圖片後也需要更新）
        await _update_topic_preview_images(topic_id)
        
        return {
            "message": "圖片已刪除",
            "data": {"id": image_id}
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"刪除圖片失敗: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{topic_id}/reorder")
async def reorder_images(
    topic_id: str = Path(..., description="主題 ID"),
    reorder_data: ImageReorderRequest = ...
):
    """
    重新排序圖片
    """
    try:
        # 檢查主題是否存在
        topic = await topic_repo.get_topic_by_id(topic_id)
        if not topic:
            raise HTTPException(
                status_code=404,
                detail=get_error_message("image.topic_not_found", get_user_language(user=current_user, request=request))
            )
        
        # 準備排序資料
        image_orders = [
            {"image_id": item.image_id, "order": item.order}
            for item in reorder_data.image_orders
        ]
        
        # 重新排序
        success = await image_repo.reorder_images(topic_id, image_orders)
        if not success:
            language = get_user_language(request=request)
            raise HTTPException(
                status_code=500,
                detail=get_error_message("image.reorder_failed", language)
            )
        
        return {
            "message": "圖片排序已更新",
            "data": {"topic_id": topic_id}
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"重新排序圖片失敗: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{topic_id}/match", response_model=ImageListResponse)
async def match_photos_for_topic(
    request: Request,
    topic_id: str = Path(..., description="主題 ID"),
    min_count: int = Query(default=8, ge=1, le=8, description="精選加候補圖池上限內再補"),
):
    """
    根據摘要／原文／標題匹配照片（分層閾值；合計最多 FEATURED_CAP）
    """
    try:
        from app.services.images.enhanced_photo_matcher import EnhancedPhotoMatcher
        from app.services.images.match_facts import PHOTO_POOL_CAP, match_fact_text, pool_slots
        from app.services.images.source_photo_clean import (
            JPEG_FEATURED_CAP,
            unique_image_docs,
            unique_photo_urls,
        )
        
        photo_matcher = EnhancedPhotoMatcher()
        
        # 取得主題資訊
        from app.services.repositories.topic_repository import TopicRepository
        topic_repo = TopicRepository()
        topic = await topic_repo.get_topic_by_id(topic_id)
        if not topic:
            raise HTTPException(
                status_code=404,
                detail=get_error_message("image.topic_not_found", get_user_language(request=request))
            )
        
        # 1. 先保存原文圖片（如果有的話）
        from app.models.image import ImageSource, ImageType
        saved_images = []
        source_images = []
        for source in topic.get("sources", []):
            if "images" in source and source["images"]:
                source_images.extend(source["images"])
        
        existing_images = await image_repo.get_images_by_topic_id(topic_id)
        max_order = max([img.get("order", 0) for img in existing_images]) if existing_images else -1
        unique_existing = unique_image_docs(existing_images, cap=PHOTO_POOL_CAP)
        slots = pool_slots(len(unique_existing))
        if slots <= 0:
            await _update_topic_preview_images(topic_id)
            return ImageListResponse(
                data=[_convert_to_response(dict(img)) for img in unique_existing]
            )

        source_url = ""
        sources = topic.get("sources") or []
        if sources and isinstance(sources[0], dict):
            source_url = str(sources[0].get("url") or "")
        if source_url and len(unique_photo_urls(source_images)) < PHOTO_POOL_CAP:
            try:
                from app.utils.article_extractor import ArticleExtractor

                extracted = await ArticleExtractor().extract_article_info(source_url)
                source_images.extend(extracted.get("images") or [])
            except Exception as exc:
                logger.warning(f"重抽原文圖失敗 {topic_id}: {exc}")
        source_images = unique_photo_urls(source_images)
        from app.services.images.source_photo_clean import photo_identity

        existing_keys = {
            photo_identity(str(img.get("url") or ""))
            for img in existing_images
            if photo_identity(str(img.get("url") or ""))
        }
        
        # 保存原文圖片（不超過圖池上限；JPEG 只存精選）
        for idx, img_url in enumerate(source_images):
            if pool_slots(len(unique_existing) + len(saved_images)) <= 0:
                break
            try:
                from app.services.images.jpeg_store import http_image_url, persist_source_jpeg

                url = http_image_url(img_url)
                key = photo_identity(url or str(img_url or ""))
                if key and key in existing_keys:
                    continue
                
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
                created = await image_repo.create_image(image_data)
                if url and (len(unique_existing) + len(saved_images)) < JPEG_FEATURED_CAP:
                    await persist_source_jpeg(image_data["id"], url)
                saved_images.append(created)
                if key:
                    existing_keys.add(key)
                max_order += 1
            except Exception as e:
                logger.warning(f"保存原文圖片失敗 {img_url}: {e}")
                continue
        
        article_text = match_fact_text(topic)
        
        if not article_text or not article_text.strip():
            language = get_user_language(request=request)
            raise HTTPException(
                status_code=400,
                detail=get_error_message("image.content_empty", language)
            )

        remaining = pool_slots(len(unique_image_docs(
            existing_images + [s for s in saved_images if isinstance(s, dict)],
            cap=PHOTO_POOL_CAP,
        )))
        if remaining <= 0:
            await _update_topic_preview_images(topic_id)
            pool = unique_image_docs(
                await image_repo.get_images_by_topic_id(topic_id),
                cap=PHOTO_POOL_CAP,
            )
            return ImageListResponse(data=[_convert_to_response(dict(img)) for img in pool])
        
        need = min(max(min_count, remaining), remaining)
        match_result = await photo_matcher.match_photos_with_layers(
            article_text=article_text,
            topic_id=topic_id,
            min_count=need
        )
        
        # 4. 保存匹配的照片到資料庫（image_type=matched）
        matched_photos = match_result.get("matched_photos", [])[:need]
        
        for idx, photo in enumerate(matched_photos):
            try:
                photo_url = str(photo.get("url") or "")
                if photo_identity(photo_url) and photo_identity(photo_url) in existing_keys:
                    continue
                image_data = {
                    "id": photo.get("id", f"img_{topic_id}_{idx}"),
                    "topic_id": topic_id,
                    "url": photo.get("url", ""),
                    "source": photo.get("source", ImageSource.UNSPLASH.value),
                    "image_type": ImageType.MATCHED.value,  # 標記為匹配圖片
                    "photographer": photo.get("photographer"),
                    "photographer_url": photo.get("photographer_url"),
                    "license": photo.get("license", "Unknown"),
                    "keywords": photo.get("keywords", []),
                    "order": max_order + idx + 1,
                    "width": photo.get("width"),
                    "height": photo.get("height"),
                    "fetched_at": datetime.utcnow(),
                    "match_score": photo.get("overall_score", 0.0),
                    "matches_item": photo.get("matches_item")
                }
                
                created = await image_repo.create_image(image_data)
                from app.services.images.jpeg_store import persist_source_jpeg

                featured_now = unique_image_docs(
                    existing_images + [s for s in saved_images if isinstance(s, dict)],
                    cap=JPEG_FEATURED_CAP,
                )
                if len(featured_now) < JPEG_FEATURED_CAP:
                    await persist_source_jpeg(image_data["id"], image_data.get("url") or "")
                saved_images.append(created if isinstance(created, dict) else image_data)
                if photo_identity(photo_url):
                    existing_keys.add(photo_identity(photo_url))
            except Exception as e:
                logger.warning(f"保存照片失敗: {e}")
                continue
        
        await _update_topic_preview_images(topic_id)
        pool = unique_image_docs(
            await image_repo.get_images_by_topic_id(topic_id),
            cap=PHOTO_POOL_CAP,
        )
        return ImageListResponse(data=[_convert_to_response(dict(img)) for img in pool])
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"匹配照片失敗: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate-match")
async def validate_photo_match(
    request: Request,
    topic_id: str = Body(..., description="主題 ID"),
    article_id: Optional[str] = Body(None, description="文章 ID")
):
    """
    驗證照片與文字匹配度
    """
    try:
        from app.services.images.enhanced_photo_matcher import EnhancedPhotoMatcher
        from app.services.repositories.content_repository import ContentRepository
        
        photo_matcher = EnhancedPhotoMatcher()
        content_repo = ContentRepository()
        
        # 取得文章內容
        content = await content_repo.get_content_by_topic_id(topic_id)
        if not content:
            from app.utils.i18n import get_user_language
            language = get_user_language(request=request)
            raise HTTPException(
                status_code=404,
                detail=get_error_message("image.topic_content_not_found", language)
            )
        
        article_text = content.get("article", "")
        
        # 取得照片
        images = await image_repo.get_images_by_topic_id(topic_id)
        
        # 驗證匹配
        validation_results = []
        core_features = photo_matcher._extract_core_features(article_text)
        
        for image in images:
            photo_dict = {
                "url": image.get("url", ""),
                "description": "",
                "keywords": image.get("keywords", [])
            }
            
            core_match_score = photo_matcher._calculate_core_match_score(core_features, photo_dict)
            
            mentioned_item = None
            for feature in core_features:
                # 檢查 feature 是否為 None 或空字串
                if feature and isinstance(feature, str) and feature.strip():
                    try:
                        if feature.lower() in str(image.get("keywords", [])).lower():
                            mentioned_item = feature
                            break
                    except AttributeError:
                        # 如果 feature 不是字串類型，跳過
                        logger.warning(f"特徵值類型錯誤: {type(feature)}, 值: {feature}")
                        continue
            
            validation_results.append({
                "mentioned_item": mentioned_item or "未提及",
                "has_matching_photo": core_match_score >= 0.85,
                "photo_id": image.get("id"),
                "match_score": core_match_score
            })
        
        overall_match = all(result["has_matching_photo"] for result in validation_results if result["mentioned_item"] != "未提及")
        
        return {
            "topic_id": topic_id,
            "validation_results": validation_results,
            "overall_match": overall_match,
            "warnings": [
                result["mentioned_item"] for result in validation_results
                if not result["has_matching_photo"] and result["mentioned_item"] != "未提及"
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"驗證照片匹配失敗: {e}")
        raise HTTPException(status_code=500, detail=str(e))
