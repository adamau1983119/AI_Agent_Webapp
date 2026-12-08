# Alter Ego 行銷週報（半套）· 2026-11-30～12-06（HKT）

> 產出：2026-12-07；**硬碟回歸複核 2026-12-08（二）** · Cloud Agent · **暫不 production upsert**  
> 2026-12-08：硬碟已回辦公室，但 **未掛入本 VM**；`backend/.env` Mongo **仍認證失敗**；`ga4-sa.json` **仍缺** → 維持半套手填。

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
| 活動 | AI AlterEgo - Search - Global |

證據：[`2026-11-30_ads.json`](./2026-11-30_ads.json)

## 3. GA4 事件（UI 手填）

| 事件 | 計數 |
|------|------|
| `sign_up` | **3** |
| `generate_post` | **7** |
| `purchase` | **0**（列表無此事件） |

同週 UI 快照（非人數 SoT）：活躍使用者 **33**／新使用者 **31**／事件總數 **316**／平均參與 **49s**；sessions 約 **30**。

證據：[`2026-11-30_ga4.json`](./2026-11-30_ga4.json)、[`2026-11-30_ga4_traffic.json`](./2026-11-30_ga4_traffic.json)

## 4. Mongo 人數

| 欄位 | 狀態 |
|------|------|
| external_new_users 等 | **N/A**（2026-12-08 再試仍認證失敗；硬碟 `.env` 未成功注入本 Agent） |

## 5. 燈號建議（草案）

- 建議：**yellow**（延續；半套不可用停損公式）
- 動作建議：`hold_budget_small`
- **禁止**將本稿當完整週 upsert，除非後補 Mongo counts

## 6. HTML

- 摘要：[`ops_weekly_report_2026-12-06.html`](./ops_weekly_report_2026-12-06.html)
- 視覺：[`ops_weekly_visual_2026-12-06.html`](./ops_weekly_visual_2026-12-06.html)

## 7. 對照

- 自訂窗 11/23～12/02（硬碟補登）≠ 本標準週。
- 下一完整週：2026-12-07～12-13（下週一）。
