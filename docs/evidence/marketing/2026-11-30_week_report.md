# Alter Ego 行銷週報 · 2026-11-30～12-06（HKT）

> **2026-12-08（二）fresh fetch**：新硬碟 `.env`；**丟棄昨日手填** · **暫不 production upsert**

## 1. 週窗

| 項 | 值 |
|----|-----|
| period-start | 2026-11-30（一） |
| period-end | 2026-12-06（日） |
| Property | Alter Ego Web `557136140` |

## 2. Ads（Google Ads API · 新抓）

| 指標 | 值 |
|------|-----|
| 費用 HKD | **11.97** |
| 點擊 | **17** |
| 曝光 | **496** |
| 來源 | `google_ads_api`（非手填） |

證據：[`2026-11-30_ads.json`](./2026-11-30_ads.json)

## 3. GA4（blocked）

| 項 | 狀態 |
|----|------|
| 事件／流量 | **未抓** |
| 原因 | `.env` 的 `GOOGLE_APPLICATION_CREDENTIALS` 指向 Windows `F:\...\json\regal-skyline-….json`；本 VM 無該檔 |
| 昨日 UI 手填 | **已丟棄** |

上傳 SA → `backend/secrets/ga4-sa.json` 後可重跑 `fetch_ga4`／`fetch_ga4_traffic`。

## 4. Mongo 人數（SoT · 新抓）

| 欄位 | 本週 | 上週（11-23～29） |
|------|------|-------------------|
| external_new_users | **5** | 32 |
| external_total_users | **46** | 46 |
| successful_generations | **0** | 0 |
| valid_members | **0** | 0 |
| active_users_30d | **0** | 1 |
| email_subscribers_total / new | **11** / **1** | 11 / 4 |

證據：[`2026-11-30_counts.json`](./2026-11-30_counts.json)

## 5. 燈號建議（草案）

- 建議：**yellow**／`hold_budget_small`
- GA4 blocked → `provisional=true`；**未** upsert

## 6. HTML

- 摘要：[`ops_weekly_report_2026-12-06.html`](./ops_weekly_report_2026-12-06.html)
- 視覺：[`ops_weekly_visual_2026-12-06.html`](./ops_weekly_visual_2026-12-06.html)

## 為什麼很多格是 —？

| 空白欄 | 原因 |
|--------|------|
| GA4 事件／sessions／落地／國家／裝置 | 缺 SA JSON |
| revenue_usd | 本環境無 Stripe 鍵 |
| successful_generations＝0 | 不是缺資料，是 Mongo 本週實為 0 |
