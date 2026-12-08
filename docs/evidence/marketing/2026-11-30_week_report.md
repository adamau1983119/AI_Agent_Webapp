# Alter Ego 行銷週報 · 2026-11-30～12-06（HKT）

> 產出：2026-12-07 半套起稿；**2026-12-08（二）HDD `.env` 上傳後補齊 Mongo** · Cloud Agent · **暫不 production upsert**

## 1. 週窗

| 項 | 值 |
|----|-----|
| period-start | 2026-11-30（一） |
| period-end | 2026-12-06（日） |
| Property | Alter Ego Web `557136140` |

## 2. Ads（手填 · 已定稿）

| 指標 | 值 |
|------|-----|
| 費用 HKD | **11.97** |
| 點擊 | **17** |
| 曝光 | **496** |
| 來源 | Google Ads UI · `ads_handfill` |

證據：[`2026-11-30_ads.json`](./2026-11-30_ads.json)

## 3. GA4 事件（UI 手填 · 本 VM 無 SA）

| 事件 | 計數 |
|------|------|
| `sign_up` | **3** |
| `generate_post` | **7** |
| `purchase` | **0**（列表無此事件） |

同週 UI 快照（非人數 SoT）：活躍使用者 **33**／新使用者 **31**／事件總數 **316**／sessions 約 **30**。

證據：[`2026-11-30_ga4.json`](./2026-11-30_ga4.json)、[`2026-11-30_ga4_traffic.json`](./2026-11-30_ga4_traffic.json)

## 4. Mongo 人數（SoT · 2026-12-08 已取）

| 欄位 | 值 |
|------|-----|
| external_new_users | **5** |
| external_total_users | **46** |
| successful_generations | **0** |
| valid_members | **0** |
| active_users_30d | **0** |
| email_subscribers_total / new | **11** / **1** |

證據：[`2026-11-30_counts.json`](./2026-11-30_counts.json)

## 5. 燈號建議（草案）

- 建議：**yellow**
- 動作建議：`hold_budget_small`
- GA4 仍手填 → `provisional=true`；**未** production upsert

## 6. HTML

- 摘要：[`ops_weekly_report_2026-12-06.html`](./ops_weekly_report_2026-12-06.html)
- 視覺：[`ops_weekly_visual_2026-12-06.html`](./ops_weekly_visual_2026-12-06.html)

## 7. 對照

- 下一完整週：2026-12-07～12-13（下週一）。
- 若要 GA4 Data API：再上傳硬碟 `json/regal-skyline-…json` → `backend/secrets/ga4-sa.json`。
