# 行銷營運週報（2026-11-30～12-06）

> **撰寫**：2026-12-08（星期二）· Cloud Agent（GA4 SA 重連＋新 ENV）  
> **期間**：HKT 週一～週日 **2026-11-30～2026-12-06**  
> **對照上週**：2026-11-23～2026-11-29  
> **SoT**：[`docs/marketing_weekly_ops_runbook.md`](../../marketing_weekly_ops_runbook.md)  
> **視覺**：[`ops_weekly_visual_2026-12-06.html`](./ops_weekly_visual_2026-12-06.html)／[`.png`](./ops_weekly_visual_2026-12-06.png)

## 1. 期間／燈號／一句總結

| 項 | 值 |
|----|-----|
| period | week · **2026-11-30～2026-12-06** HKT |
| env | production（草稿；**未** upsert） |
| provisional | **false**（GA4 SA 連線 OK） |
| traffic_light | **yellow**（草稿建議；待 CEO 拍板） |
| funnel breakpoint | `signup_to_first_compose` |
| 停損 | 本週 Ads **11.97**；trailing 未觸 Review／Reassessment 門檻 |

**一句**：GA4 SA 重連成功；本週 sessions **35**／engaged **13**、Ads **11.97／17／496**、Mongo 新客 **5**／總 **46**、compose **0**；GA4 `sign_up` **3**／`generate_post` **7**；落地主為 `/dashboard`（**25**）——維持黃燈、不加薪預算。

## 2. KPI

| 指標 | 本週 | 上週 | 來源 |
|------|-----:|-----:|------|
| external_new_users | **5** | 32 | Mongo |
| external_total_users | **46** | 46 | Mongo |
| valid_members | **0** | 0 | Mongo |
| successful_generations | **0** | 0 | Mongo |
| email_subscribers_total／new | **11／1** | 11／4 | Mongo |
| ga4_sign_up | **3** | 1 | GA4 Data API（≠ 外部新客） |
| ga4_generate_post（g_post） | **7** | 5 | GA4（視覺第三列必顯示） |
| ga4_purchase | **0** | 0 | GA4 |
| ga4_topic_open／again | **21／12** | 8／5 | GA4（網頁調整後事件） |
| ga4_guest_charge_cta_click | **2** | 0 | GA4 |
| Tier A topic_open／again／users／return7d | **80／5／75／2** | （對照週見 `2026-11-23_tier_a.json`） | Mongo interactions |
| ads_spend_hkd／clicks／impr | **11.97／17／496** | 17.41／18／823 | Ads API |
| sessions／engaged | **35／13** | 38／9 | GA4 traffic |
| page_views | **107** | — | GA4 traffic |
| revenue_usd | — | — | 無資料 |

## 3. 流量摘要

- **medium**：referral **19**、(none) **16**
- **landing**：`/dashboard` **25**（71%）、`/login` **3**
- **country**：Japan **14**、Taiwan **5**、China **4**、Hong Kong **4**
- **device**：mobile **60%**／desktop **40%**

## 4. 漏斗

- 本週新客 **5** → compose **0**；`new_without_compose=5`
- breakpoint＝`signup_to_first_compose`

## 5. 證據檔

- `2026-11-30_{counts,ga4,ga4_traffic,ads,funnel,week_assembled,week_draft}.json`
- `2026-11-23_{counts,ga4,ga4_traffic,ads,week_assembled,week_draft}.json`（對照週）
- `ops_weekly_visual_2026-12-06.html`／`.png`

## 6. 待 CEO

1. 確認燈號（建議 **yellow**）後是否 `upsert --env production`
2. Sheet／Looker 是否本輪覆寫（本輪未自動 push）
