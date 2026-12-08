"""
Topic 資料模型
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


class Category(str, Enum):
    """主題分類（公開產卡五頻道 · Select shop）"""
    FASHION = "fashion"
    FOOD = "food"
    TREND = "trend"
    ENTERTAINMENT = "entertainment"
    FINANCE = "finance"


class Status(str, Enum):
    """主題狀態"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    DELETED = "deleted"


class SourceStyle(BaseModel):
    """來源風格資訊"""
    tone: Optional[str] = Field(None, description="語調（如：新聞報導、輕鬆分享等）")
    structure: Optional[str] = Field(None, description="結構（如：短段落、長段落等）")
    vocabulary: Optional[str] = Field(None, description="詞彙風格（如：專業術語、通俗易懂等）")


class SourceInfo(BaseModel):
    """資料來源資訊"""
    type: str = Field(..., description="來源類型（news/youtube/rss）")
    name: str = Field(..., description="來源名稱")
    url: str = Field(..., description="來源 URL")
    title: Optional[str] = Field(None, description="來源標題（可選，預設使用 name）")
    fetched_at: Optional[datetime] = Field(None, description="取得時間（可選）")
    verified: bool = Field(default=True, description="是否驗證")
    verified_at: Optional[str] = Field(None, description="驗證時間（可選）")
    reliability: Optional[str] = Field(None, description="可靠性（可選）")
    keywords: Optional[List[str]] = Field(None, description="關鍵字列表（可選）")
    # 新增欄位
    images: Optional[List[str]] = Field(default_factory=list, description="原文圖片 URL 列表（og:image 或 <img> 標籤）")
    language: Optional[str] = Field(None, description="原文語言（如：en、zh等）")
    style: Optional[SourceStyle] = Field(None, description="原文風格分析")
    original_content: Optional[str] = Field(None, description="原文完整內容（用於 AI 改寫）")
    original_title: Optional[str] = Field(None, description="原始標題（如果是翻譯的話）")
    
    def __init__(self, **data):
        # 如果沒有 title，使用 name
        if 'title' not in data or not data.get('title'):
            data['title'] = data.get('name', '')
        # 如果沒有 fetched_at，使用 verified_at
        if 'fetched_at' not in data or not data.get('fetched_at'):
            if 'verified_at' in data and data.get('verified_at'):
                from datetime import datetime
                try:
                    if isinstance(data['verified_at'], str):
                        data['fetched_at'] = datetime.fromisoformat(data['verified_at'].replace('Z', '+00:00'))
                    else:
                        data['fetched_at'] = data['verified_at']
                except:
                    pass
        super().__init__(**data)


class Topic(BaseModel):
    """Topic 資料模型"""
    id: str = Field(..., description="主題唯一識別碼")
    title: str = Field(..., min_length=1, max_length=200, description="主題標題")
    category: Category = Field(..., description="主題分類")
    status: Status = Field(default=Status.PENDING, description="主題狀態")
    source: str = Field(..., min_length=1, description="主要來源")
    sources: List[SourceInfo] = Field(default_factory=list, description="資料來源列表")
    generated_at: datetime = Field(default_factory=datetime.utcnow, description="生成時間")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="更新時間")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="建立時間")
    
    # 階段 1 新增欄位（向後兼容，所有欄位都是可選的）
    preview_images: Optional[List[str]] = Field(default_factory=list, description="預覽圖片 URL 列表（階段 1：只生成 1 張）")
    is_expanded: bool = Field(default=False, description="是否已展開（用戶是否已點擊生成完整內容）")
    generation_config: Optional[Dict[str, Any]] = Field(default=None, description="生成配置（用於記錄生成時的參數）")
    description: Optional[str] = Field(None, max_length=200, description="主題內容摘要（約30字）")
    summary_flash: Optional[str] = Field(
        None, max_length=400, description="Flash 提煉摘要（~300 字；v7 LLM 事實源）"
    )

    # Phase 7：多語言支援
    display_language: Optional[str] = Field(default="zh-TW", description="標題/摘要的顯示語言（zh-TW/en/ja）")
    original_title: Optional[str] = Field(None, description="原始標題（來源語言，通常為英文/日文）")
    titles_i18n: Optional[Dict[str, str]] = Field(
        None, description="多語言標題快取（zh-TW/ja 等）"
    )

    # v7 Discover SKU
    public_feed_flag: bool = Field(default=False, description="公共主題牆卡片")
    source_lang: Optional[str] = Field(default=None, description="原文語言（公共卡通常 en）")
    source_country: Optional[str] = Field(
        default=None, description="來源國別（ISO 簡碼；PF-M metadata 伏筆）"
    )
    is_trend_alert: bool = Field(default=False, description="趨勢警報標記（v7.1 伏筆；MVP 不跑 job）")
    # P2–P6 optional
    trend_evidence: Optional[Dict[str, Any]] = Field(None, description="Trends 證據結構")
    trend_claim_allowed: Optional[bool] = Field(None, description="可否宣稱搜尋上升")
    trend_copy_mode: Optional[str] = Field(None, description="rising_ok | hold_no_evidence")
    posting_potential: Optional[Dict[str, Any]] = Field(None, description="Posting Potential")
    editorial_analysis_i18n: Optional[Dict[str, Any]] = Field(
        None, description="靈感分析 JSON by lang；不進 Gen po"
    )

    model_config = ConfigDict(use_enum_values=True)
