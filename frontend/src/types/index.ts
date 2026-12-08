// 來源資訊類型
export interface SourceInfo {
  url?: string
  name?: string
  type?: string
  original_content?: string
  originalContent?: string
  language?: string
}

// 主題類型
export interface Topic {
  id: string
  title: string
  category: 'fashion' | 'food' | 'trend' | 'entertainment' | 'finance'
  status: 'pending' | 'confirmed' | 'deleted'
  source: string
  sources?: SourceInfo[]  // 來源列表（包含原始文章連結）
  generatedAt?: string  // 可選，後端可能使用 generated_at
  generated_at?: string  // 後端格式
  createdAt?: string  // 可選，後端可能使用 created_at
  created_at?: string  // 後端格式
  updatedAt?: string
  updated_at?: string  // 後端格式
  imageCount?: number
  wordCount?: number
  // 階段 1 新增欄位
  previewImages?: string[]  // 預覽圖片 URL 列表（前端格式）
  preview_images?: string[]  // 預覽圖片 URL 列表（後端格式）
  isExpanded?: boolean      // 是否已展開
  description?: string      // 主題內容摘要（約30字）
  summaryFlash?: string
  summary_flash?: string
  sourceContentI18n?: Record<string, string>
  source_content_i18n?: Record<string, string>
  translatedSourceContent?: string
  translated_source_content?: string
  // Phase 7: 多語言支援
  displayLanguage?: string  // 標題顯示語言（zh-TW/en/ja）
  display_language?: string // 後端格式
  originalTitle?: string    // 原始標題（來源語言）
  original_title?: string   // 後端格式
  titlesI18n?: Record<string, string>
  titles_i18n?: Record<string, string>
  descriptionI18n?: Record<string, string>
  description_i18n?: Record<string, string>
  titleScriptMismatch?: boolean
  title_script_mismatch?: boolean
  /** Content Locale：API 已解析之語言 */
  contentLocale?: string
  content_locale?: string
  localeResolved?: boolean
  locale_resolved?: boolean
  /** 新管線標記：有值＝今晚起新產卡（可顯示靈感區） */
  trendEvidence?: Record<string, unknown> | null
  trend_evidence?: Record<string, unknown> | null
  trendCopyMode?: string | null
  trend_copy_mode?: string | null
}

// 內容類型
export interface Content {
  id: string
  topicId: string
  article: string
  script: string
  wordCount: number
  estimatedDuration: number
  modelUsed: string
  version: number
  /** 目前 article/script 所屬語言；缺則視為收集語 */
  contentLanguage?: string
  /** 後端譯文尚未就緒，應自動重試 */
  translationPending?: boolean
}

// 圖片類型
export interface Image {
  id: string
  topicId: string
  url: string
  source: string
  photographer: string
  license: string
  order: number
}

// 圖片來源類型
export type ImageSource = 
  | 'unsplash'
  | 'pexels'
  | 'pixabay'
  | 'google_custom_search'
  | 'duckduckgo'

// 使用者偏好類型
export interface UserPreferences {
  fashionWeight: number
  foodWeight: number
  trendWeight: number
  keywords: string[]
  excludedKeywords: string[]
}

// 排程類型
export interface Schedule {
  date: string
  timeSlot: string
  status: 'completed' | 'processing' | 'pending'
  topicsCount: number
  completedAt?: string
}

