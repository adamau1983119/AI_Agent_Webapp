# 按鈕測試 ID 架構表 (Button Test ID Architecture)

> **版本**: v1.0.0  
> **更新日期**: 2026-02-05  
> **專案**: Influencers AI Agents  
> **用途**: 自動化測試（React Testing Library / Cypress / Playwright）

---

## 📋 目錄

1. [命名規範](#命名規範)
2. [導航類 (Navigation)](#1-導航類-navigation)
3. [認證類 (Authentication)](#2-認證類-authentication)
4. [表單類 (Forms)](#3-表單類-forms)
5. [操作類 (Actions)](#4-操作類-actions)
6. [輔助類 (Utility)](#5-輔助類-utility)
7. [測試範例](#測試範例)

---

## 命名規範

### 格式

```
data-testid="{類型}-{位置}-{功能}"
```

### 類型前綴

| 前綴 | 類型 | 說明 |
|------|------|------|
| `btn-` | 按鈕 | 可點擊的按鈕元素 |
| `link-` | 連結 | 導航連結 (Link/a) |
| `input-` | 輸入框 | 文字輸入、密碼框等 |
| `form-` | 表單 | 表單容器 |
| `modal-` | 彈窗 | 模態框 |
| `card-` | 卡片 | 卡片元素 |
| `menu-` | 選單 | 下拉選單 |
| `icon-` | 圖示按鈕 | 僅圖示的按鈕 |

### 位置代碼

| 代碼 | 位置 |
|------|------|
| `sidebar` | 側邊欄 |
| `header` | 頁首 |
| `login` | 登入頁 |
| `register` | 註冊頁 |
| `forgot` | 忘記密碼頁 |
| `lang` | 語言選擇頁 |
| `landing` | 登入前介紹頁 |
| `dashboard` | 控制面板 |
| `topics` | 主題列表 |
| `discover` | 探索（公共主題牆） |
| `topic` | 主題詳情 |
| `channels` | 頻道管理 |
| `inspiration` | 靈感策劃 |
| `settings` | 設定頁 |

---

## 1. 導航類 (Navigation)

### 1.1 Sidebar 導航

| Test ID | 元素 | 功能 | 目標路由 |
|---------|------|------|----------|
| `link-sidebar-logo` | Logo | 返回首頁 | `/dashboard` |
| `link-sidebar-dashboard` | 選單項 | 今日熱門 | `/dashboard` |
| `link-sidebar-topics` | 選單項 | 主題列表 — **側欄隱藏**；路由／testid 保留（Header 搜尋仍進 `/topics`） | `/topics` |
| `link-sidebar-discover` | 選單項 | 探索（公共主題牆）— **側欄隱藏**；路由／testid 保留 | `/discover` |
| `link-sidebar-my-channel` | 選單項 | 我的頻道 | `/my-channel` |
| `link-sidebar-channels` | 選單項 | 頻道管理 | `/channels` |
| `link-sidebar-inspiration` | 選單項 | 靈感策劃 — **側欄隱藏**；路由／testid 保留 | `/inspiration` |
| `link-sidebar-style` | 選單項 | 風格檔案 | `/style-profile` |
| `link-sidebar-publish` | 選單項 | 一鍵發布（頁面只顯示敬請期待，側欄不掛即將推出） | `/publish` |
| `link-sidebar-social` | 選單項 | 社群連結（側欄不掛即將推出） | `/social-connect` |
| `link-sidebar-preferences` | 選單項 | 偏好設定 — **側欄隱藏**；路由／testid 保留 | `/preferences` |
| `link-sidebar-schedule` | 選單項 | 排程管理 | `/schedule` |
| `btn-sidebar-logout` | 按鈕 | 登出 | `/login` |

### 1.2 Header 導航

| Test ID | 元素 | 功能 | 目標路由/動作 |
|---------|------|------|---------------|
| `btn-header-menu` | 按鈕 | 漢堡選單 | 開啟 Sidebar |
| `btn-header-notification` | 按鈕 | 通知 | 開啟通知 |
| `btn-header-lang` | 按鈕 | 語言選擇 | 開啟語言選單 |
| `menu-header-lang` | 選單 | 語言下拉 | - |
| `btn-header-lang-zh` | 選項 | 繁體中文 | 切換語言 |
| `btn-header-lang-en` | 選項 | English | 切換語言 |
| `btn-header-lang-ja` | 選項 | 日本語 | 切換語言 |
| `btn-header-user` | 按鈕 | 用戶選單 | 開啟用戶選單 |
| `menu-header-user` | 選單 | 用戶下拉 | - |
| `link-header-settings` | 連結 | 設定 | `/settings` |
| `link-header-credits` | 連結 | 點數餘額 | `/settings?tab=billing` |
| `btn-header-logout` | 按鈕 | 登出 | `/login` |
| `link-header-login` | 連結 | 登入 | `/login` |
| `link-header-register` | 連結 | 註冊 | `/register` |

### 1.3 Dashboard（v8 · 僅主題卡）

> **2026-08-12**：Dashboard 精簡為只顯示主題卡；日曆／統計／快速操作／今日熱門列表已隱藏。側欄導航仍可進各頁。

| Test ID | 元素 | 功能 | 目標路由 |
|---------|------|------|----------|
| `dashboard-topic-cards-only` | 頁面容器 | Dashboard 根節點（僅主題卡） | `/dashboard` |
| `btn-dashboard-tab-all` | 按鈕 | 頭條 Tab：全部 | 篩選今日全部（五頻道） |
| `btn-dashboard-tab-fashion` | 按鈕 | 頭條 Tab：時尚美妝 | `/dashboard?tab=fashion` 直接歷史 |
| `btn-dashboard-tab-food` | 按鈕 | 頭條 Tab：健康飲食 | `/dashboard?tab=food` 直接歷史 |
| `btn-dashboard-tab-trend` | 按鈕 | 頭條 Tab：AI 科技趨勢 | `/dashboard?tab=trend` 直接歷史 |
| `btn-dashboard-tab-entertainment` | 按鈕 | 頭條 Tab：亞洲娛樂 | `/dashboard?tab=entertainment` 直接歷史 |
| `btn-dashboard-tab-finance` | 按鈕 | 頭條 Tab：環球股市 | `/dashboard?tab=finance` 直接歷史 |
| `btn-dashboard-more-fashion` | 按鈕 | 全部區：更多時尚美妝 → 時尚美妝 Tab | 不跳 `/topics` |
| `btn-dashboard-more-food` | 按鈕 | 全部區：更多健康飲食 → 健康飲食 Tab | 不跳 `/topics` |
| `btn-dashboard-more-trend` | 按鈕 | 全部區：更多 AI 科技趨勢 → 趨勢 Tab | 不跳 `/topics` |
| `btn-dashboard-more-entertainment` | 按鈕 | 全部區：更多亞洲娛樂 → 娛樂 Tab | 不跳 `/topics` |
| `btn-dashboard-more-finance` | 按鈕 | 全部區：更多環球股市 → 股市 Tab | 不跳 `/topics` |
| `btn-dashboard-more-archive` | 按鈕 | **隱藏**（分類 Tab 進頁即歷史；列保留不刪） | — |
| `link-dashboard-topics` | 連結 | 空狀態瀏覽主題（Header 搜尋同頁；側欄不放入口） | `/topics` |
| `link-dashboard-channels` | 連結 | ~~我的頻道~~ **已移除（改側欄）** | — |
| `link-dashboard-inspiration` | 連結 | ~~靈感策劃~~ **已移除（改側欄）** | — |
| `link-dashboard-style` | 連結 | ~~風格檔案~~ **已移除（改側欄）** | — |
| `section-dashboard-first-run` | 區塊 | 新人歡迎與二選一（尚未完成 Alter Ego 且未選過） | `/dashboard` |
| `btn-dashboard-first-run-channel` | 按鈕 | 了解如何自設頻道 | `/onboarding/alter-ego` |
| `btn-dashboard-first-run-compose` | 按鈕 | 了解如何生成貼文 | 開始公眾導覽 |
| `page-publish-soon` | 頁面 | 一鍵發布只顯示敬請期待 | `/publish` |

### 1.4 Discover 公共主題牆（v7 PF-4）

| Test ID | 元素 | 功能 |
|---------|------|------|
| `page-discover` | 頁面容器 | `/discover` 根節點 |
| `discover-page-title` | 標題 | 頁面主標 |
| `discover-page-subtitle` | 副標 | 說明文字 |
| `discover-feed-skeleton` | 骨架 | 載入中占位 |
| `discover-feed-grid` | 網格 | 卡片列表容器 |
| `card-discover-feed-{n}` | 卡片 | 第 n 張公共主題卡（0-based） |
| `card-discover-feed-{n}-title` | 文字 | 卡片標題 |
| `card-discover-feed-{n}-description` | 文字 | 卡片摘要 |
| `card-discover-feed-{n}-category` | 標籤 | 分類徽章 |
| `card-discover-feed-{n}-source` | 文字 | 來源名稱 |

### 1.5 MyChannel（v7.1 · MC-4～MC-6）

| Test ID | 元素 | 功能 |
|---------|------|------|
| `heading-my-channel` | 標題 | `/my-channel` 主標 |
| `text-my-channel-balance` | 文字 | 點數餘額 |
| `panel-my-channel-empty` | 區塊 | 空 feed／無頻道提示 |
| `panel-my-channel-templates` | 區塊 | 熱門模板列表（無頻道） |
| `btn-my-channel-template-{id}` | 連結 | 套用模板 → 建立頻道 |
| `btn-my-channel-create-channel` | 連結 | 建立頻道 |
| `btn-my-channel-go-discover` | 連結 | 探索 |
| `list-my-channel-feed` | 列表 | feed 卡 |
| `btn-my-channel-unlock-{id}` | 按鈕 | 解鎖原文 |
| `link-my-channel-source-{id}` | 連結 | 開啟原文 |
| `list-my-channel-slots` | 列表 | 最多三格設立板 |
| `btn-my-channel-enter-{id}` | 連結 | 進入頻道 |
| `btn-my-channel-adjust-{id}` | 連結 | 已移出設立板；調整只在頻道管理 |
| `btn-my-channel-delete-{id}` | 按鈕 | 已移出設立板；取消只在頻道管理 |
| `heading-channel-manage` | 標題 | 頻道管理 |
| `text-channels-manage-empty` | 文字 | 尚未設定時請去我的頻道 |
| `btn-channels-manage-go-my-channel` | 連結 | 空狀態裡的「我的頻道」 |
| `list-channels-manage` | 列表 | 已設立頻道，只有編輯與取消 |
| `btn-channels-manage-edit-{id}` | 連結 | 調整（編輯） |
| `btn-channels-manage-cancel-{id}` | 按鈕 | 取消這個頻道 |
| `btn-channels-manage-cancel-dismiss` | 按鈕 | 關閉取消警告 |
| `btn-channels-manage-cancel-confirm` | 按鈕 | 確認取消，記錄與主題卡一併刪除 |
| `btn-channels-manage-retry` | 按鈕 | 載入失敗後重試 |
| `btn-my-channel-add-slot` | 連結 | ＋ 我的頻道 |
| `btn-my-channel-delete-cancel` | 按鈕 | 關閉取消確認 |
| `btn-my-channel-delete-confirm` | 按鈕 | 確認取消頻道 |
| `heading-my-channel-personal` | 標題 | 我的自選頻道 |
| `list-my-channel-switch` | 列表 | 只切換已成立頻道 |
| `btn-my-channel-switch-{id}` | 連結 | 切到該頻道 |

---

## 2. 認證類 (Authentication)

### 2.0 Landing 介紹頁（`/welcome`）

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-landing-register` | 按鈕 | 主 CTA「看看今天選了什麼」→ `/dashboard`（先瀏覽主題卡；註冊改在扣點彈窗） |
| `btn-landing-login` | 連結 | Header 登入 |
| `btn-landing-login-hero` | 按鈕 | Hero 次 CTA → `/login` |
| `section-welcome-credit-offer` | 區塊 | Welcome 主題卡下「免費登入禮遇」 |
| `btn-welcome-offer-register` | 按鈕 | 立即行動 → `/register`；GA4 `offer_register` |
| `btn-welcome-offer-login` | — | **已移除**（Welcome 禮遇卡不再顯示） |
| `btn-landing-lang-zh` | 按鈕 | 切換繁體中文 |
| `btn-landing-lang-en` | 按鈕 | 切換 English |
| `btn-landing-lang-ja` | 按鈕 | 切換日本語 |
| `link-landing-terms` | 連結 | 使用條款 |
| `link-landing-privacy` | 連結 | 隱私政策 |
| `link-landing-sitemap` | 連結 | 網站地圖 → `/sitemap`。歡迎頁、條款、隱私、網站地圖頁尾同一列 |
| `link-sitemap-zh` | 連結 | 網站地圖頁 → `/welcome` |
| `link-sitemap-en` | 連結 | 網站地圖頁 → `/en` |
| `link-sitemap-ja` | 連結 | 網站地圖頁 → `/ja` |
| `link-sitemap-terms` | 連結 | 網站地圖頁 → `/terms` |
| `link-sitemap-privacy` | 連結 | 網站地圖頁 → `/privacy` |
| `btn-landing-footer-lang-zh` | 按鈕 | 頁尾切換繁體中文。歡迎頁、條款、隱私 |
| `btn-landing-footer-lang-en` | 按鈕 | 頁尾切換 English。歡迎頁、條款、隱私 |
| `btn-landing-footer-lang-ja` | 按鈕 | 頁尾切換日本語。歡迎頁、條款、隱私 |
| `card-landing-feature-*` | 卡片 | 功能卡（trends／aiWrite 等） |
| `link-landing-credits` | 連結 | 捲到點數黑帶 | `#credits` |
| `section-landing-credits` | 區塊 | 訪客點數包三卡 | `/welcome#credits` |
| `btn-landing-fx-usd` | 按鈕 | 顯示 USD | 僅換算 |
| `btn-landing-fx-twd` | 按鈕 | 顯示 TWD | 僅換算 |
| `btn-landing-fx-cny` | 按鈕 | 顯示 CNY | 僅換算 |
| `btn-landing-fx-hkd` | 按鈕 | 顯示 HKD | 僅換算 |
| `btn-landing-fx-jpy` | 按鈕 | 顯示 JPY | 僅換算 |
| `card-landing-pack-usd3` | 卡片 | US$3／900 點（訪客） | `/login` |
| `card-landing-pack-usd5` | 卡片 | US$5／1,750 點（訪客） | `/login` |
| `card-landing-pack-usd10` | 卡片 | US$10／4,000 點（訪客） | `/login` |
| `btn-landing-pack-usd3` | 連結 | 訪客選 US$3 | `/login` |
| `btn-landing-pack-usd5` | 連結 | 訪客選 US$5 | `/login` |
| `btn-landing-pack-usd10` | 連結 | 訪客選 US$10 | `/login` |
| `list-landing-pack-rights-usd3` | 列表 | US$3 權益勾叉 | — |
| `list-landing-pack-rights-usd5` | 列表 | US$5 權益勾叉 | — |
| `list-landing-pack-rights-usd10` | 列表 | US$10 權益勾叉 | — |
| `link-landing-credits-login` | 連結 | 登入後購買 | `/login` |

### 2.1 語言選擇頁

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-lang-zh` | 按鈕 | 選擇繁體中文 |
| `btn-lang-en` | 按鈕 | 選擇 English |
| `btn-lang-ja` | 按鈕 | 選擇日本語 |
| `btn-lang-reset` | 按鈕 | 重置語言 |

### 2.2 登入頁

| Test ID | 元素 | 功能 |
|---------|------|------|
| `form-login` | 表單 | 登入表單 |
| `input-login-email` | 輸入框 | Email 輸入 |
| `input-login-password` | 輸入框 | 密碼輸入 |
| `btn-login-toggle-password` | 按鈕 | 顯示/隱藏密碼 |
| `btn-login-submit` | 按鈕 | 登入提交 |
| `btn-login-google` | 按鈕 | Google 登入 |
| `btn-login-guest` | 按鈕 | 訪客瀏覽 |
| `link-login-forgot` | 連結 | 忘記密碼 |
| `link-login-register` | 連結 | 前往註冊 |
| `btn-login-back` | 按鈕 | 返回 |
| `btn-login-lang` | 按鈕 | 切換語言 |

### 2.3 註冊頁

| Test ID | 元素 | 功能 |
|---------|------|------|
| `form-register` | 表單 | 註冊表單 |
| `input-register-name` | 輸入框 | 姓名輸入 |
| `input-register-email` | 輸入框 | Email 輸入 |
| `input-register-password` | 輸入框 | 密碼輸入 |
| `input-register-confirm` | 輸入框 | 確認密碼 |
| `select-register-lang` | 選擇器 | 語言偏好 |
| `checkbox-register-terms` | 核取方塊 | 同意條款 |
| `btn-register-submit` | 按鈕 | 註冊提交 |
| `btn-register-google` | 按鈕 | Google 註冊 |
| `link-register-login` | 連結 | 前往登入 |
| `btn-register-back` | 按鈕 | 返回 |
| `btn-register-lang` | 按鈕 | 切換語言 |

### 2.4 忘記密碼頁

| Test ID | 元素 | 功能 |
|---------|------|------|
| `form-forgot` | 表單 | 忘記密碼表單 |
| `input-forgot-email` | 輸入框 | Email 輸入 |
| `btn-forgot-submit` | 按鈕 | 提交 |
| `btn-forgot-back` | 按鈕 | 返回登入 |
| `link-forgot-login` | 連結 | 返回登入連結 |
| `btn-forgot-lang` | 按鈕 | 切換語言 |

---

## 3. 表單類 (Forms)

### 3.1 搜尋表單

| Test ID | 元素 | 功能 |
|---------|------|------|
| `form-header-search` | 表單 | Header 搜尋 |
| `input-header-search` | 輸入框 | 搜尋輸入 |
| `btn-header-search-clear` | 按鈕 | 清除搜尋 |

### 3.2 主題編輯

| Test ID | 元素 | 功能 |
|---------|------|------|
| `form-topic-edit` | 表單 | 主題編輯表單 |
| `input-topic-title` | 輸入框 | 標題輸入 |
| `input-topic-summary` | 輸入框 | 摘要輸入 |
| `btn-topic-save` | 按鈕 | 儲存 |
| `btn-topic-cancel` | 按鈕 | 取消 |

---

## 4. 操作類 (Actions)

### 4.1 Dashboard 操作

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-dashboard-generate` | 按鈕 | ~~立即生成今日主題~~ **已移除**（改由排程 04:00 HKT 自動產卡） |
| `btn-dashboard-delete` | 按鈕 | ~~刪除今日主題~~ **已移除** |
| `btn-dashboard-retry` | 按鈕 | 重試載入（連線／429 錯誤區；無固定 testid） |

### 4.2 主題操作

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-topic-edit` | 按鈕 | 編輯主題 |
| `btn-topic-confirm` | 按鈕 | 確認主題 |
| `btn-topic-delete` | 按鈕 | 刪除主題 |
| `btn-topic-generate` | 按鈕 | 生成內容 |
| `btn-topic-regenerate` | 按鈕 | 重新生成 |
| `btn-topic-back` | 按鈕 | 返回列表 |

### 4.3 圖片操作

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-image-add` | 按鈕 | 新增圖片 |
| `btn-image-match` | 按鈕 | 智能匹配 |
| `btn-image-search` | 按鈕 | 搜尋圖片 |
| `btn-image-delete` | 按鈕 | 刪除圖片 |
| `btn-image-reorder` | 按鈕 | 排序圖片 |

### 4.4 互動按鈕

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-interact-like` | 按鈕 | 喜歡 |
| `btn-interact-dislike` | 按鈕 | 不喜歡 |
| `btn-interact-share` | 按鈕 | 分享 |
| `btn-interact-copy` | 按鈕 | 複製 |

### 4.5 頻道 AI 助手與建立精靈表單 (`CreateChannel.tsx`)

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-channels-create-back` | 按鈕 | 返回頻道列表 |
| `link-channels-phasec-skip-to-form` | 連結 | 這頁不再顯示。建立只走助手 |
| `panel-channels-create-form` | 區塊 | 三步驟表單仍在程式裡，這頁不再顯示 |
| `panel-channels-form-collapsed-hint` | 區塊 | 這頁不再顯示。建立只走助手 |
| `btn-channels-expand-wizard-form` | 按鈕 | 這頁不再顯示。建立只走助手 |
| `btn-channels-collapse-wizard-form` | 按鈕 | 這頁不再顯示。建立只走助手 |
| `btn-channels-step1-category-{category}` | 按鈕 | Step1 選類別。建立選單不顯示 `lego`／`cosplay`／`other`；個人成長、旅遊仍顯示。列保留 |
| `btn-channels-step1-next` | 按鈕 | Step1 → Step2 |
| `btn-channels-step2-region-{region}` | 按鈕 | Step2 選地區（與 `ChannelRegion` 值一致） |
| `note-channels-step2-global-pack` | 說明 | 該區沒有在地來源時顯示「使用全球包」 |
| `input-channels-step2-keyword` | 輸入 | 類別為 `other` 時自訂關鍵字 |
| `btn-channels-step2-keyword-add` | 按鈕 | 新增關鍵字 |
| `btn-channels-step2-keyword-remove-{index}` | 按鈕 | 移除第 index 個關鍵字 |
| `btn-channels-step2-prev` | 按鈕 | Step2 → Step1 |
| `btn-channels-step2-next` | 按鈕 | Step2 → Step3 |
| `input-channels-step3-name` | 輸入 | Step3 頻道名稱 |
| `input-channels-step3-description` | 輸入 | Step3 頻道描述 |
| `panel-channels-step3-preview` | 區塊 | Step3 預覽卡 |
| `btn-channels-step3-prev` | 按鈕 | Step3 → Step2 |
| `btn-channels-step3-submit` | 按鈕 | 建立頻道（主 CTA，在助手內） |
| `btn-channels-assist-source-{index}` | 按鈕 | 訂閱來源勾選。前 5 個為推薦，名單不足 5 個時全部先勾 |
| `link-channels-assist-source-{index}` | 連結 | 來源名稱開新分頁。RSS 開網站首頁 |
| `btn-channels-assist-to-naming` | 按鈕 | 來源夠數後，進入為頻道命名 |
| `btn-channels-assist-name-{index}` | 按鈕 | 三個名稱其中一個（0／1／2） |
| `btn-channels-assist` | 按鈕 | 這頁不再顯示。建立只走助手，不再提供收起後再展開 |
| `btn-channels-assist-minimize` | 按鈕 | 這頁不再顯示。建立只走助手 |
| `btn-channels-assist-close` | 按鈕 | 這頁不再顯示。建立只走助手 |
| `panel-channels-create-summary` | 區塊 | 建立前摘要（名稱／描述／類別／地區／RSS 數；Phase B，助手開啟時顯示） |
| `panel-channels-assist-request-error` | 區塊 | Phase C：`/channels/assist` 失敗時助手內提示 |
| `btn-channels-assist-error-dismiss` | 按鈕 | 關閉助手內分析錯誤橫幅 |
| `panel-channels-guided-load-error` | 區塊 | 精靈選項載入失敗 |
| `btn-channels-guided-retry` | 按鈕 | 重新載入精靈選項 |
| `text-channels-phasec-step-hint` | 文字 | Phase C：步驟圓圈與精靈敘事對齊說明（助手開啟時） |
| `panel-channels-assist-feed-action-error` | 區塊 | Phase C：表單區 RSS 池／白名單／validate／建立失敗時，助手內同步橫幅（助手開啟時） |
| `btn-channels-assist-feed-error-dismiss` | 按鈕 | 關閉上述表單區錯誤橫幅 |
| `link-channels-assist-go-to-form` | 連結 | 這頁不再顯示。建立只走助手 |
| `btn-channels-mobile-summary-drawer` | 按鈕 | 小螢幕：開啟「步驟與摘要」底抽屜 |
| `btn-channels-mobile-drawer-backdrop` | 按鈕 | 抽屜遮罩（關閉） |
| `btn-channels-mobile-drawer-close` | 按鈕 | 抽屜標題列關閉 |
| `text-channels-mobile-drawer-step-hint` | 文字 | 抽屜內步驟說明（與 `text-channels-phasec-step-hint` 同文案） |
| `btn-channels-mobile-drawer-go-form` | 按鈕 | 這頁不再顯示。建立只走助手 |
| `input-channels-assist` | 輸入框 | AI 助手輸入。可選，置頂 |
| `btn-channels-assist-submit` | 按鈕 | 提交助手輸入 |
| `btn-channels-assist-confirm` | 按鈕 | 確認應用結果 |
| `btn-channels-assist-modify` | 按鈕 | 修改輸入 |
| `btn-channels-assist-preset-{key}` | 按鈕 | 這頁不再顯示。常見組合已從建立頁拿掉 |
| `btn-channels-assist-quick-category-{category}` | 按鈕 | 這頁不再顯示。其他類別列已從建立頁拿掉 |
| `btn-channels-guided-escape` | 按鈕 | 這頁不再顯示。建立只走助手 |
| `btn-channels-assist-quick-region-{region}` | 按鈕 | 快捷選擇地區（全部 8 個地區） |
| `btn-channels-step2-pool-add-{index}` | 按鈕 | Step 2 候選池「加入」已選（index 為候選列表序號） |
| `btn-channels-step2-selected-remove-{index}` | 按鈕 | Step 2 已選來源「移除」（index 為已選列表序號） |
| `source-preview-{index}` | 卡片 | 來源預覽卡片（含 favicon/網域/類型標籤） |
| `source-link-{index}` | 連結 | 訪問來源按鈕 |

### 4.6 頻道詳情頁 (`ChannelDetail.tsx`)

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-channel-detail-back` | 按鈕 | 返回我的頻道 |
| `btn-channel-detail-collect` | 按鈕 | 請按此掣出主題卡 10 |
| `btn-channel-detail-edit` | 連結 | 跳轉到頻道設定頁 |
| `channel-detail-topics-grid` | 區塊 | 過往與本次主題卡格子 |
| `select-channel-edit-category` | 選單 | 調整類別 |
| `select-channel-edit-region` | 選單 | 調整地區 |

### 4.7 頻道設定頁 (`ChannelEdit.tsx`)

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-channel-edit-back` | 按鈕 | 返回頻道詳情 |
| `input-channel-edit-name` | 輸入框 | 頻道名稱 |
| `input-channel-edit-description` | 輸入框 | 頻道描述 |
| `input-channel-edit-keyword` | 輸入框 | 關鍵字輸入 |
| `btn-channel-edit-add-keyword` | 按鈕 | 添加關鍵字 |
| `btn-channel-edit-remove-keyword-{index}` | 按鈕 | 移除關鍵字 |
| `radio-channel-edit-status-active` | 單選 | 狀態：啟用 |
| `radio-channel-edit-status-paused` | 單選 | 狀態：暫停 |
| `btn-channel-edit-submit` | 按鈕 | 儲存變更 |
| `btn-channel-edit-delete` | 按鈕 | 刪除頻道 |
| `btn-channel-edit-delete-cancel` | 按鈕 | 取消刪除 |
| `btn-channel-edit-delete-confirm` | 按鈕 | 確認刪除 |

### 4.8 主題列表頁 (`Topics.tsx`)

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-topics-view-infinite` | 按鈕 | 切換到無限滾動模式 |
| `btn-topics-view-pagination` | 按鈕 | 切換到分頁模式 |
| `topic-card-{topicId}` | 卡片 | 主題卡片（可點擊） |

### 4.9 主題詳情頁 (`TopicDetail.tsx`)

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-topic-detail-back` | 按鈕 | 返回頭條（保留分類 Tab；無歷史則 `/dashboard`） |
| `btn-topic-detail-jump-post` | 按鈕 | **隱藏**（保留 testid）；改由一鍵出 po |
| `section-topic-detail-one-tap` | 區塊 | 一鍵出 po 緊湊模組（標題下、主題圖上） |
| `section-topic-detail-one-tap-preview` | 區塊 | 未按／按後矮預覽（摘要＋圖） |
| `text-topic-detail-one-tap-hint` | 文字 | 市場化說明（台／日 LINE；英郵件／Messages） |
| `btn-topic-detail-one-tap-post` | 按鈕 | 一鍵產出約 500 字＋標題圖（生成不扣點；BTN-ACT-TOPIC-018） |
| `btn-topic-detail-one-tap-share` | 按鈕 | 下載／分享；成功後扣 20（`ae_one_tap_pack`；BTN-ACT-TOPIC-019）；已付顯示「已付」；桌面下載 txt+jpg、手機系統分享 |
| `input-topic-detail-one-tap-edit` | 輸入 | 一鍵產出後可編輯貼文預覽（再下載／套用進階用最新文） |
| `btn-topic-detail-one-tap-apply-advanced` | 按鈕 | 套用到進階編輯（同包不另扣；BTN-ACT-TOPIC-020） |
| `sticky-topic-howto-onetap` | 區塊 | P4 sticky：教學片＋一鍵出 po |
| `video-topic-howto` | 影片 | P5 一鍵 how-to（zh-TW／en＝CN+ENG；ja＝JP） |
| `section-topic-inspiration` | 區塊 | P4 靈感分析 4 部份（**僅新管線卡**有 `trend_evidence` 才 mount；舊卡零節點） |
| `btn-topic-inspiration-load` | 按鈕 | **已移除／開卡自動載入**（P3；testid 保留於架構表追溯，UI 不渲染） |
| `block-inspiration-brand`／`search`／`audience`／`angle` | 區塊 | 靈感四塊圖文列點（僅新管線卡） |
| `list-topic-detail-related` | 列表 | 相關／推薦三卡（**P4 凍結不變**） |
| `text-topic-detail-one-tap-advanced` | 文字 | 進階組裝區標籤（與一鍵路徑分開扣點） |
| `btn-topic-detail-view-translated` | 按鈕 | 源文章新聞報道：切換查看翻譯內容 |
| `btn-topic-detail-view-original` | 按鈕 | 源文章新聞報道：切換查看英文原文 |
| `link-topic-detail-original-article` | 連結 | 查看原始媒體出處外部文章 |
| `btn-topic-detail-edit` | 按鈕 | 編輯主題（v8 詳情頁已隱藏，保留架構） |
| `btn-topic-detail-confirm` | 按鈕 | 確認主題 |
| `btn-topic-detail-delete` | 按鈕 | 刪除主題 |
| `btn-topic-detail-generate` | 按鈕 | 生成內容 |
| `btn-topic-detail-regenerate` | 按鈕 | 重新生成內容 |
| `btn-topic-detail-add-image` | 按鈕 | 新增圖片（v8 詳情頁已隱藏，保留架構） |
| `btn-topic-detail-match-photos` | 按鈕 | 智能匹配照片（精選 4 張＋候補最多 4 張；圖池滿 8 張停用） |
| `btn-topic-detail-search-images` | 按鈕 | 搜尋圖片（v8 詳情頁已隱藏，保留架構） |
| `btn-topic-card-translate` | 按鈕 | 主題卡：譯為目前語言（v7 Phase 4 改為語系切換自動 standard；保留 testid 供手動重試元件） |
| `btn-topic-card-kol-style` | 按鈕 | 主題卡：網紅風格（kol_style Flash 按需） |
| `btn-topic-card-show-collected` | 按鈕 | 主題卡：顯示收集時標題 |
| `btn-topic-detail-translate-display` | 按鈕 | 詳情：譯為目前語言（標題／摘要） |
| `btn-topic-detail-kol-style` | 按鈕 | 詳情：網紅風格（kol_style Flash 按需） |
| `btn-topic-detail-show-collected` | 按鈕 | 詳情：顯示收集時標題（**隱藏**；保留 testid；一鍵主路不顯示） |
| `btn-topic-detail-translate-article` | 按鈕 | 詳情：按需翻譯源文章報道（GET 仍 overlay） |
| `topic-detail-fact-summary-badge` | 標籤 | 詳情：顯示事實摘要徽章 |
| `topic-detail-source-extract-fallback` | 標籤 | 詳情：源文抽取失敗改顯示摘要提示 |
| `btn-images-download-jpeg` | 按鈕 | 精選縮圖：下載 sRGB JPG |
| `btn-images-preview-download-jpeg` | 按鈕 | 圖片預覽：下載 sRGB JPG |

### 4.10 發文套件 Post Kit (`PostKitPanel.tsx` · 嵌入 `TopicDetail.tsx`)

| testid | 類型 | 說明 |
|--------|------|------|
| `section-postkit` | 區塊 | 發文套件主區 |
| `btn-postkit-generate-platform-copy` | 按鈕 | 按需手動觸發生成該平台專屬文案 (JIT) |
| `input-postkit-title-1`～`3` | 單選 | 標題候選 |
| `btn-postkit-copy-title-1`～`3` | 按鈕 | 複製標題候選 |
| `btn-postkit-copy-body` | 按鈕 | 複製內文 |
| `btn-postkit-copy-script` | 按鈕 | 複製腳本 |
| `btn-postkit-copy-hashtags` | 按鈕 | 複製 Hashtag |
| `btn-postkit-copy-image-1`～`N` | 按鈕 | 複製圖片 URL |
| `btn-postkit-copy-all` | 按鈕 | 複製全部文字 |
| `btn-publish-goto-topics` | 按鈕 | `/publish` L0 導向主題列表 — **頁面不再掛載，列保留** |

> **2026-09-03**：上列 Post Kit testid **保留**（檔案／門禁）；詳情主路改掛 `PostComposerPanel`（舊面板 `{false &&}` 不掛載）。

### 4.10b 社群發文組裝器 (`PostComposerPanel.tsx` · 嵌入 `TopicDetail.tsx`；示範頁 `/compose-sample`)

| testid | 類型 | 說明 |
|--------|------|------|
| `section-composer` | 區塊 | 組裝器主區 |
| `text-composer-demo-badge` | 文字 | 示範模式徽章（僅 `mode=demo`） |
| `btn-composer-platform-facebook` | 按鈕 | 平台 Facebook |
| `btn-composer-platform-instagram` | 按鈕 | 平台 Instagram |
| `btn-composer-platform-threads` | 按鈕 | 平台 Threads（**MVP UI 隱藏**；testid 列保留） |
| `btn-composer-style-professional` 等 | 按鈕 | 五風格（須進 Prompt tone card） |
| `btn-composer-length-100`／`150` | 按鈕 | **MVP UI 隱藏**（鍵保留） |
| `btn-composer-length-500`／`1500` | 按鈕 | 短 ≤500／長 ≤1500（IG／FB） |
| `text-composer-session-credits` | 文字 | 本主題組裝已用點數（MVP 隱藏） |
| `btn-composer-generate-pack` | 按鈕 | 生成發文套件（短 −1／長 −2；demo 不扣點） |
| `btn-composer-demo-reset` | 按鈕 | 重設示範狀態 |
| `section-composer-keep` | 區塊 | Keep tray（highlight／自寫） |
| `input-composer-keep` | 輸入 | 自寫保留句 |
| `btn-composer-keep-add` | 按鈕 | 加入保留格 |
| `btn-composer-keep-chip-{i}` | 按鈕 | 移除第 i 條保留句 |
| `section-composer-drafts` | 區塊 | 最多 3 份草稿匣 |
| `btn-composer-draft-1`～`3` | 按鈕 | 載入草稿 |
| `btn-composer-intent-intentPunchier` 等 | 按鈕 | 修訂意圖 chip |
| `input-composer-intent-custom` | 輸入 | 自訂修訂方向 |
| `input-composer-body` | 輸入 | 正文（可手改） |
| `btn-composer-body-ok` | 按鈕 | 正文 OK → 顯示標題／Hashtag |
| `btn-composer-regen-title` | 按鈕 | 重產 3 標題（−{n}，短 10／長 20） |
| `btn-composer-regen-body` | 按鈕 | 重產內文（−{n}，短 10／長 20；帶 keep／intent） |
| `btn-composer-regen-hashtags` | 按鈕 | 重產 3 組 Hashtag（−{n}，短 10／長 20） |
| `btn-composer-title-1`～`3` | 按鈕 | 選標題填入整體文章 |
| `btn-composer-hashtag-set-1`～`3` | 按鈕 | 選 Hashtag 組填入 |
| `btn-composer-copy-all` | 按鈕 | 複製整體文章 |
| `section-composer-whole` | 區塊 | 整體文章預覽 |
| `text-composer-generating` | 文字 | 整體文章區：生成中，完成後才扣點 |
| `page-compose-sample` | 頁面 | `/compose-sample` 示範／練習頁 |
| `page-guest-sample` | 頁面 | `/guest-sample` 瀏覽器語系示範。不改 `/` |
| `text-guest-sample-showing` | 文字 | 這一頁採用的語言與來源 |
| `btn-guest-sample-lang-zh` | 按鈕 | 示範頁改看繁體中文（`?lang=zh-TW`） |
| `btn-guest-sample-lang-en` | 按鈕 | 示範頁改看 English |
| `btn-guest-sample-lang-ja` | 按鈕 | 示範頁改看日本語 |
| `btn-guest-charge-register` | 按鈕 | 未登入扣點彈窗：立即行動，前往 `/register`（禮遇卡版面） |
| `btn-guest-charge-login` | 按鈕 | 未登入扣點彈窗：登入，前往 `/login` |
| `btn-guest-charge-cancel` | 按鈕 | 關閉未登入扣點彈窗 |
| `btn-topic-detail-back-sticky` | 按鈕 | 直向固定返回 `/dashboard?tab=分類` |
| `page-welcome-sample` | 頁面 | `/welcome-sample` 直向歡迎示範 |
| `btn-welcome-sample-register` | 按鈕 | 示範頁前往 `/register` |
| `btn-welcome-sample-login` | 按鈕 | 示範頁前往 `/login` |
| `list-welcome-sample-topics` | 列表 | 示範頁當日主題卡 |
| `list-welcome-topics` | 列表 | 正式 Welcome 直向當日主題卡 |
| `page-topic-layout-sample` | 頁面 | `/topic-layout-sample` 直向詳情示範 |
| `page-guest-charge-sample` | 頁面 | `/guest-charge-sample` 繁中＋日文雙卡示範 |
| `card-guest-charge-sample-zh` | 區塊 | 繁中示範卡 |
| `card-guest-charge-sample-ja` | 區塊 | 日文示範卡 |
| `btn-guest-charge-sample-register-zh` | 按鈕 | 繁中卡免費開始 → `/register` |
| `btn-guest-charge-sample-login-zh` | 按鈕 | 繁中卡登入 → `/login` |
| `btn-guest-charge-sample-cancel-zh` | 按鈕 | 繁中卡取消 → `/dashboard` |
| `btn-guest-charge-sample-register-ja` | 按鈕 | 日文卡無料で始める → `/register` |
| `btn-guest-charge-sample-login-ja` | 按鈕 | 日文卡登入 → `/login` |
| `btn-guest-charge-sample-cancel-ja` | 按鈕 | 日文卡取消 → `/dashboard` |
| `btn-topic-layout-back` | 按鈕 | 示範頁返回 `/dashboard` |
| `btn-topic-layout-jump` | 按鈕 | 示範頁捲到下方，不要求登入 |
| `list-topic-layout-related` | 列表 | 示範頁同分類卡 |
| `list-topic-detail-related` | 列表 | 正式詳情直向同分類卡 |
| `link-mobile-topic` | 連結 | 直向主題卡，前往 `/topics/:id` |
| `btn-dashboard-lang-zh` | 按鈕 | Dashboard 改繁中 |
| `btn-dashboard-lang-en` | 按鈕 | Dashboard 改 English |
| `btn-dashboard-lang-ja` | 按鈕 | Dashboard 改日本語 |
| `heading-compose-sample` | 標題 | 練習頁主標 |
| `compose-coach-strip` | 區塊 | 三步驟教練條 |
| `btn-compose-sample-to-topic` | 連結 | 導向真實主題（Dashboard） |
| `link-sidebar-compose-sample` | 側欄 | 組裝練習入口 — **側欄隱藏**；路由／testid 保留 |
| `section-title-image-sample` | 區塊 | WWW 標題圖 Sample 根 |
| `section-www-topic-card` | 區塊 | Who What Wear 示範主題卡 |
| `link-title-image-sample-source` | 連結 | 原文 Who What Wear |
| `grid-title-image-sample-photos` | 區塊 | 精選 2×2 |
| `btn-title-image-pick-photo-{id}` | 按鈕 | 選定底圖 |
| `section-title-image-sample-kit` | 區塊 | Post Kit heading 選區 |
| `btn-title-image-heading-1`～`3` | 按鈕 | 選 heading |
| `btn-postkit-open-title-image` | 按鈕 | 展開標題圖舞台 |
| `section-title-image` | 區塊 | 標題圖三料齊舞台 |
| `btn-title-image-style-a`／`b`／`c` | 按鈕 | 選風格 |
| `img-title-image-preview` | 圖 | 疊字預覽 |
| `text-title-image-missing` | 文案 | 缺料提示 |
| `btn-title-image-render` | 按鈕 | 示範生成（不扣點） |
| `btn-title-image-download` | 按鈕 | 下載 JPG |
| `section-title-image-edit-demo` | 區塊 | 標題圖編輯 Demo（compose-sample） |
| `btn-title-edit-demo-photo-{id}` | 按鈕 | Demo 選底圖 |
| `btn-title-edit-demo-heading-{n}` | 按鈕 | Demo 選標題 |
| `btn-title-edit-demo-writing-{h\|v}` | 按鈕 | 橫排／直書 |
| `btn-title-edit-demo-face-{hei\|song\|kai}` | 按鈕 | 字款（黑／宋／楷）；不再掛載，列保留 |
| `btn-title-edit-demo-bg-{black\|white\|navy\|…}` | 按鈕 | 標題底色（10 色） |
| `btn-title-edit-demo-v-{top\|middle\|bottom}` | 按鈕 | 垂直位置 |
| `btn-title-edit-demo-h-{left\|center\|right}` | 按鈕 | 水平位置 |
| `btn-title-edit-demo-font-{sm\|md\|lg}` | 按鈕 | 字級 |
| `btn-title-edit-demo-confirm` | 按鈕 | 確認下載 JPG（最終生成） |
| `btn-title-edit-demo-ok` | 按鈕 | （舊）OK 合成；已改為即時預覽 |
| `img-title-edit-demo-preview` | 圖 | 即時預覽 |
| `btn-title-edit-demo-download` | 按鈕 | （舊）下載；已併入 confirm |
| `section-title-image-edit-live` | 區塊 | TopicDetail 標題圖編輯（對齊 Demo） |
| `btn-title-edit-live-photo-{id}` | 按鈕 | 選精選底圖（經 proxy） |
| `btn-title-edit-live-heading-{n}` | 按鈕 | 選 Compose／主題標題 |
| `btn-title-edit-live-writing-{h\|v}` | 按鈕 | 橫排／直書 |
| `btn-title-edit-live-face-{hei\|song\|kai}` | 按鈕 | 字款；不再掛載，列保留 |
| `btn-title-edit-{demo\|live}-face-{noto-sans-tc\|noto-serif-tc\|noto-sans-hk\|lxgw-wenkai-tc\|huninn\|noto-sans-jp\|noto-serif-jp\|biz-udp-gothic\|biz-udp-mincho\|m-plus-1\|inter\|roboto\|open-sans\|poppins\|montserrat}` | 按鈕 | 字款：介面語言各顯示 5 款 |
| `btn-title-edit-live-bg-{…}` | 按鈕 | 標題底色 |
| `btn-title-edit-live-v-{…}`／`h-{…}`／`font-{…}` | 按鈕 | 位置／字級 |
| `btn-title-edit-live-confirm` | 按鈕 | 確認下載標題圖 JPG（扣 10 點） |
| `img-title-edit-live-preview` | 圖 | TopicDetail 即時預覽 |
| `banner-compose-unsaved` | 橫幅 | 離開遺失警告 |

### 4.10c 公眾主題卡導覽 (`PublicTourCoach.tsx` · Dashboard／TopicDetail)

| Test ID | 元素 | 功能 |
|---------|------|------|
| `panel-tour-public` | 區塊 | 錨定七拍教練（對準目標；找不到目標時落回底部） |
| `frame-tour-public-anchor` | 框 | 目標外框 |
| `text-tour-public-progress` | 文字 | 步驟 n／7 |
| `section-composer-platform` | 區塊 | 組裝器平台（Facebook／Instagram） |
| `section-composer-length` | 區塊 | 組裝器字數（在風格之上） |
| `section-composer-style` | 區塊 | 組裝器風格 |
| `card-tour-public-target` | 卡片 | Dashboard 高亮目標卡 |
| `btn-tour-public-next` | 按鈕 | 下一步（第 1–6 拍） |
| `btn-tour-public-skip-step` | 按鈕 | 略過此步 |
| `btn-tour-public-skip-all` | 按鈕 | 略過整段導覽 |
| `btn-tour-public-copy-ig` | 按鈕 | 複製全文並開 Instagram |
| `btn-tour-public-finish` | 按鈕 | 完成導覽（留在原頁） |

### 4.10d 我的頻道空態導覽 (`McEmptyTourCoach.tsx`)

| Test ID | 元素 | 功能 |
|---------|------|------|
| `panel-tour-mc` | 區塊 | 建頻道／專屬卡交接教練 |
| `btn-tour-mc-create` | 按鈕 | 前往 `/channels/create` |
| `btn-tour-mc-skip` | 按鈕 | 關閉交接（去掉 `mcTour`） |

### 4.10 內容生成面板 (`ContentGenerationPanel.tsx`)

| Test ID | 元素 | 功能 |
|---------|------|------|
| `content-generation-panel` | 容器 | 內容生成設定面板 |
| `btn-content-gen-toggle` | 按鈕 | 展開/收合設定面板 |
| `btn-content-style-{style}` | 按鈕 | 風格選擇（professional/casual/humorous/storytelling/educational） |
| `btn-content-format-{format}` | 按鈕 | 輸出格式選擇（article/script/both） |
| `btn-content-article-length-{length}` | 按鈕 | 文章長度選擇（300/500/800/1200） |
| `btn-content-script-duration-{duration}` | 按鈕 | 腳本時長選擇（15/30/60/90） |
| `btn-content-gen-start` | 按鈕 | 開始生成/重新生成 |

---

## 5. 輔助類 (Utility)

### 5.1 彈窗

| Test ID | 元素 | 功能 |
|---------|------|------|
| `modal-delete-confirm` | 彈窗 | 刪除確認 |
| `btn-modal-confirm` | 按鈕 | 確認 |
| `btn-modal-cancel` | 按鈕 | 取消 |
| `modal-login-prompt` | 彈窗 | 登入提示 |
| `btn-prompt-login` | 按鈕 | 前往登入 |
| `btn-prompt-register` | 按鈕 | 前往註冊 |
| `btn-prompt-cancel` | 按鈕 | 取消 |

### 5.2 分頁

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-page-prev` | 按鈕 | 上一頁 |
| `btn-page-next` | 按鈕 | 下一頁 |
| `btn-page-number` | 按鈕 | 頁碼 |

### 5.3 篩選

| Test ID | 元素 | 功能 |
|---------|------|------|
| `btn-filter-reset` | 按鈕 | 重置篩選 |
| `select-filter-category` | 選擇器 | 分類篩選 |
| `select-filter-status` | 選擇器 | 狀態篩選 |

---

## 測試範例

### React Testing Library

```typescript
import { render, screen, fireEvent } from '@testing-library/react';

// 測試登入表單
test('should submit login form', async () => {
  render(<Login />);
  
  const emailInput = screen.getByTestId('input-login-email');
  const passwordInput = screen.getByTestId('input-login-password');
  const submitButton = screen.getByTestId('btn-login-submit');
  
  fireEvent.change(emailInput, { target: { value: 'test@example.com' } });
  fireEvent.change(passwordInput, { target: { value: 'password123' } });
  fireEvent.click(submitButton);
  
  // 驗證結果...
});
```

### Cypress

```typescript
// 測試導航
describe('Navigation', () => {
  it('should navigate to topics page', () => {
    cy.visit('/dashboard');
    cy.get('[data-testid="link-sidebar-topics"]').click();
    cy.url().should('include', '/topics');
  });
  
  it('should open language menu', () => {
    cy.get('[data-testid="btn-header-lang"]').click();
    cy.get('[data-testid="menu-header-lang"]').should('be.visible');
    cy.get('[data-testid="btn-header-lang-en"]').click();
  });
});
```

### Playwright

```typescript
import { test, expect } from '@playwright/test';

test('login flow', async ({ page }) => {
  await page.goto('/login');
  
  await page.getByTestId('input-login-email').fill('test@example.com');
  await page.getByTestId('input-login-password').fill('password123');
  await page.getByTestId('btn-login-submit').click();
  
  await expect(page).toHaveURL('/topics');
});
```

---

## 維護指南

---

### 設定頁 · 點數購買（v8）

| Test ID | 元素 | 功能 | 目標路由 |
|---------|------|------|----------|
| `btn-settings-tab-billing` | 按鈕 | 設定：點數分頁 | `/settings?tab=billing` |
| `panel-settings-billing` | 區塊 | 點數餘額與購買 | `/settings?tab=billing` |
| `text-settings-credits-balance` | 文字 | 目前點數 | — |
| `btn-settings-buy-usd3` | 按鈕 | US$3／1,800 點 Checkout | Stripe |
| `btn-settings-buy-usd5` | 按鈕 | US$5／3,500 點 Checkout | Stripe |
| `btn-settings-buy-usd10` | 按鈕 | US$10／8,000 點 Checkout | Stripe |
| `btn-settings-fx-usd` | 按鈕 | 設定貨架顯示 USD | 僅換算 |
| `btn-settings-fx-twd` | 按鈕 | 設定貨架顯示 TWD | 僅換算 |
| `btn-settings-fx-cny` | 按鈕 | 設定貨架顯示 CNY | 僅換算 |
| `btn-settings-fx-hkd` | 按鈕 | 設定貨架顯示 HKD | 僅換算 |
| `btn-settings-fx-jpy` | 按鈕 | 設定貨架顯示 JPY | 僅換算 |
| `card-settings-pack-usd3` | 卡片 | 設定 US$3 卡 | Stripe |
| `card-settings-pack-usd5` | 卡片 | 設定 US$5 卡 | Stripe |
| `card-settings-pack-usd10` | 卡片 | 設定 US$10 卡 | Stripe |
| `list-settings-pack-rights-usd3` | 列表 | 設定 US$3 權益勾叉 | — |
| `list-settings-pack-rights-usd5` | 列表 | 設定 US$5 權益勾叉 | — |
| `list-settings-pack-rights-usd10` | 列表 | 設定 US$10 權益勾叉 | — |
| `text-composer-need-credits` | 文字 | 組裝 402 旁說明 | — |
| `btn-composer-buy-credits` | 連結 | 組裝 402 旁購買 | `/settings?tab=billing` |
| `btn-my-channel-buy-credits-*` | 連結 | 解鎖 402 旁購買 | `/settings?tab=billing` |

### Ops Style Trainer（2026-09-17）

| data-testid | 類型 | 說明 | 路由／備註 |
|-------------|------|------|------------|
| `page-ops-style-trainer` | 頁面 | 風格訓練窗 | `/ops/style-trainer` |
| `link-sidebar-ops-style-trainer` | 連結 | Sidebar（admin／tester） | `/ops/style-trainer` |
| `ops-trainer-dropzone` | 區域 | 拖放／貼圖 | — |
| `input-ops-trainer-text` | 輸入 | 貼正文 | — |
| `input-ops-trainer-url` | 輸入 | 貼 URL | — |
| `btn-ops-trainer-analyze` | 按鈕 | 開始解析 | POST `/ops/trainer/analyze` |
| `btn-ops-trainer-reanalyze` | 按鈕 | 重新解析 | — |
| `btn-ops-trainer-confirm` | 按鈕 | 確認存 Mongo | POST `/ops/trainer/confirm` |
| `chk-ops-trainer-negative` | 勾選 | 反面教材 | — |
| `input-ops-trainer-slot-*` | 輸入 | 五槽 | prefix/fact/quote/context/ending |
| `ops-trainer-coverage` | 文字 | n/18 覆蓋 | — |
| `ops-trainer-skeleton` | 狀態 | 右欄解析中 Skeleton（灰條） | — |
| `ops-trainer-left-busy` | 狀態 | 左欄解析中文字提示 | — |

### 新增按鈕時

1. 確定類型前綴（btn-/link-/input-等）
2. 確定位置代碼
3. 添加功能描述
4. 在此文件新增記錄
5. 在代碼中添加 `data-testid`

### 命名原則

- 使用小寫英文
- 使用連字符分隔
- 保持簡潔明確
- 避免重複 ID

---

## 版本歷史

| 版本 | 日期 | 變更說明 |
|------|------|----------|
| v1.2.0 | 2026-07-21 | 新增 MyChannel MC-4～MC-6 testid（模板／解鎖） |
| v1.0.0 | 2026-02-05 | 初始版本 - 完整按鈕測試 ID 定義 |
| v1.1.0 | 2026-02-07 | 新增: AI助手預設組合按鈕、來源卡片增強、內容生成面板(風格/格式/長度/時長) |

---

> **注意**: 此文件應與程式碼保持同步。每次新增或修改按鈕時，請同步更新此架構表。

