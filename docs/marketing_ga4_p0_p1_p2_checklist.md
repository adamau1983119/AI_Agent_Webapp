# GA4 P0／P1／P2 驗收清單（一鍵＋topic_open＋五類）

> **日期**：2026-12-01  
> **範圍**：Board「哪格貨架」＋一鍵有效性；**不**改 Core `fetch_ga4`  
> **Measurement**：`G-F38Q4L6CPV` · Property `557136140`  
> **程式**：[`frontend/src/lib/analytics.ts`](../frontend/src/lib/analytics.ts)  
> **合約**：[`marketing_analytics_ai_contract.md`](./marketing_analytics_ai_contract.md)

---

## 兼容性鐵律（改碼／後台）

- **不**把下列事件寫進 Core（`sign_up`／`generate_post`／`purchase` 以外）
- **不**送 `topic_title`／email／user id
- **≥7 日**勿標 Key event；**勿**拿去優化 Ads
- Internal Traffic＝排除＋有效（`staff-office`／`staff-home`）
- 無新按鈕、無新可見文案、無 i18n 鍵、不改 `generate_content`／扣點／按鈕 testid

---

## P0（今日 · GA4 後台 · 零改碼／合入後仍須手做）

### P0-1 自訂維度（Event-scoped）

| 參數名 | 用途 |
|--------|------|
| `topic_category` | 貨架／五類 |
| `topic_id` | 單卡 |
| `surface` | dashboard／welcome／public／my_channel |
| `platform` | web_share／download（分享） |
| `source` | one_tap／compose（intent） |
| `authenticated` | `1`／`0`（intent） |
| `language` | 可選 |
| `previous_topic`／`current_topic` | topic_open_again |
| `cta_id` | Welcome／guest CTA（若尚未） |

### P0-2 Events 列表應出現

既有：`topic_open`、`topic_open_again`、`one_tap_*`、`welcome_cta_click`、`guest_charge_cta_click`  
新增（部署本分支後）：`topic_category_view`、`generate_intent`、`share_intent`

### P0-3 Explore

| Explore | 設定 | 有效判準 |
|---------|------|----------|
| A 貨架 | `topic_open` 與／或 `topic_category_view` × `topic_category` | 五類值出現；asia_ent／markets 可對照 |
| B 一鍵 | impression→click→generate_success→share_success（拆 surface／platform） | 外部 ledger 非 staff＞0 才談轉換 |
| C 意圖 | `generate_intent`（`authenticated=0` vs `1`） | 訪客意圖＞0 且 click＝0 → 卡在登入／點數 |

### P0-4 手測（正式域 Network）

- 開卡：`en=topic_open`＋`ep.topic_category`
- Dashboard 切 tab：`en=topic_category_view`
- 訪客點一鍵生成：`en=generate_intent`（**即使**彈登入／禮遇卡）
- 分享：`en=share_intent`＋成功後 `one_tap_share_success` 含 `platform`

### P0 當日核證（2026-12-01）

| 項 | 狀態 | 證據 |
|----|------|------|
| P0-1 自訂維度 | ✅ | `topic_category`／`topic_id`／`surface`／`platform`／`source`／`authenticated`（＋`cta_id`） |
| P0-2 近期事件 | ✅ | 可見 `topic_open`／`one_tap_*`／`welcome_cta_click` 等（**勿**標重要活動） |
| P0-3 Explore 骨架 | ✅ | 列＝Topic category；篩選＝`topic_open` |
| Explore 類別實值 | ⏳ | 多 `(not set)`＝維度新建不回填＋內部篩 |
| Network 開卡 | ✅ | `en=topic_open`；`ep.topic_category=entertainment`；`ep.topic_id=topic_entertainment_20261201060934_2` |
| P2 三事件正式域 | ⏳ | 待合 main／部署後再驗 |

日收：[`evidence/marketing/2026-12-01_day_ops_ga4_p0_p1_p2.md`](./evidence/marketing/2026-12-01_day_ops_ga4_p0_p1_p2.md)

---

## P1（五類部署日＝Day0）

| 檢查 | PASS | 證據（2026-12-01） |
|------|------|-------------------|
| 正式域 Dashboard 五類 tab | ✅ | 時尚美妝／健康飲食／AI 科技趨勢／亞洲娛樂／環球股市 |
| Welcome 五段 | ✅ | 五標題齊 |
| 亞洲娛樂有卡 | ✅ | `?tab=entertainment` 可見 KATSEYE 等 |
| **Day0** | ✅ | **2026-12-01**（本輪核證） |
| 正式域 slug | ✅ | Network／URL＝**`entertainment`**／**`finance`**（testid 同；舊文件 `asia_ent`／`markets` 勿混用） |
| Explore 自 Day0 起見新類值 | ⏳ | 維度當日註冊；以 Network 為準 |
| 每日產卡 30／五類 | ⏳ | Select shop 日額＝**30**；運維另核 |

**P1 UI＝PASS**；GA4 類別拆分＝Day0 後持續觀察。

---

## P2（本輪已實作 · 不進 Core）

| 事件 | 觸發 | 參數 |
|------|------|------|
| `topic_category_view` | Dashboard tab（非 all）；Welcome 各類有卡時（session 去重） | `topic_category`、`surface` |
| `generate_intent` | 一鍵生成鈕（**先於** requireAuth）；進階 compose 各生成鈕 | `source`、`topic_id`、`topic_category`、`authenticated` |
| `share_intent` | 一鍵分享鈕（先於 requireAuth） | `platform`＝web_share｜download |

**刻意不做**：`topic_title`、`topic_detail_click`（與 `topic_open` 重複）、WhatsApp／Line 細平台（系統 share 不暴露目標 app）。

---

## 下週 KPI 敘事（Board）

主看：Topic Open／Category／Generate Intent／Share Intent／Return  
輔看：Sessions／Sign up（**不當**外部新客）
