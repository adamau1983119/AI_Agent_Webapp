# 行銷營運週報（2026-11-30～12-06）＋上週對照

> **撰寫**：2026-12-08（星期二）· Cloud Agent（GA4 SA 重連＋視覺 v1.2）  
> **本週**：HKT 週一～週日 **2026-11-30～2026-12-06**（橙 This week）  
> **上週**：HKT **2026-11-23～2026-11-29**（灰 Last week）  
> **SoT**：[`docs/marketing_weekly_ops_runbook.md`](../../marketing_weekly_ops_runbook.md)、[`docs/marketing_alter_ego_ops_layout_spec.md`](../../marketing_alter_ego_ops_layout_spec.md)  
> **視覺**：[`ops_weekly_visual_2026-12-06.html`](./ops_weekly_visual_2026-12-06.html)／[`.png`](./ops_weekly_visual_2026-12-06.png)（橙／灰對照）

## 1. 期間／燈號／一句總結

| 項 | 值 |
|----|-----|
| period | week · **2026-11-30～2026-12-06** HKT |
| 對照上週 | **2026-11-23～2026-11-29** |
| env | production（草稿；**未** upsert） |
| provisional | **false** |
| traffic_light | **yellow**（草稿建議；待 CEO 拍板） |
| funnel breakpoint | `signup_to_first_compose`（本週＝上週同） |
| 停損 | 本週 Ads **11.97**；未觸 Review／Reassessment |

**一句**：流量穩（sessions **35→38** 微降、engaged **13←9** 升）；Ads 降到 **11.97／17／496**；Mongo 新客由上週暴衝 **32** 回落到 **5**（總池仍 **46**）；**compose 連續 0**；但網頁主轉換 **g_post 7←5**、GA4 `topic_open` **21←8**、Mongo Tier A open **80**／users **75**——人有逛卡、仍卡在註冊→首次 compose。維持黃燈、不加薪。

## 2. KPI 本週 vs 上週（橙／灰）

| 指標 | 本週（橙） | 上週（灰） | WoW | 來源 |
|------|----------:|----------:|-----|------|
| sessions | **35** | 38 | ▼7.9% | GA4 traffic |
| engaged_sessions | **13** | 9 | ▲44.4% | GA4 |
| page_views | **107** | 66 | ▲62% | GA4 |
| external_new_users | **5** | 32 | ▼84.4% | Mongo |
| external_total_users | **46** | 46 | flat | Mongo |
| valid_members | **0** | 0 | flat | Mongo |
| successful_generations（compose） | **0** | 0 | flat | Mongo |
| email_subscribers_total／new | **11／1** | 11／4 | new↓ | Mongo |
| ga4_sign_up | **3** | 1 | ▲200% | GA4（≠ 外部新客） |
| **ga4_generate_post（g_post）** | **7** | **5** | ▲40% | GA4 必看 |
| ga4_purchase | **0** | 0 | flat | GA4 |
| ga4_topic_open／again | **21／12** | 8／5 | ▲ | GA4 網頁事件 |
| ga4_guest_charge_cta_click | **2** | 0 | new | GA4 |
| Tier A topic_open | **80** | 97 | ▼17.5% | Mongo |
| Tier A open_again | **5** | 7 | ▼28.6% | Mongo |
| Tier A open_users | **75** | 46 | ▲63% | Mongo |
| Tier A return_7d | **2** | 0 | new | Mongo |
| ads_spend_hkd／clicks／impr | **11.97／17／496** | 17.41／18／823 | 花費↓ | Ads API |
| revenue_usd | — | — | — | Stripe 無資料 |

## 3. 流量（本週 vs 上週）

### Medium（sessions）

| medium | 本週 | 上週 |
|--------|-----:|-----:|
| referral | **19** | 14 |
| (none) | **16** | 23 |
| organic | **0** | 1 |
| cpc | **0** | 0 |

**讀法**：付費 cpc sessions 連續接近 0；本週 referral 反超 direct。

### Landing（sessions）

| Landing | 本週 | 佔本週 |
|---------|-----:|------:|
| `/dashboard` | **25** | 71% |
| `/login` | 3 | 9% |
| `/dashboard?tab=…` | 2 | 6% |
| `/register`／主題卡 | 其餘 | — |
| `/language` | **0** | 0% |

上週 dashboard 落地約 **26**、language **0**——訪客入口改版後落地持續偏 Dashboard（對齊 11-12 改版訊號）。

### Country／Device

| | 本週 | 上週（摘要） |
|--|------|-------------|
| Country Top | Japan **14**、TW **5**、CN **4**、HK **4** | Japan 主導延續 |
| Device | mobile **60%**（21）／desktop **40%**（14） | 仍偏手機 |

## 4. 轉換／漏斗（網頁調整後必看）

| 項 | 本週 | 上週 |
|----|-----:|-----:|
| g_post（GA4 generate_post） | **7** | 5 |
| Mongo compose | **0** | 0 |
| external_new_in_period | **5** | 32 |
| new_without_compose | **5** | 32 |
| new_with_compose_in_period | **0** | 0 |
| breakpoint | `signup_to_first_compose` | 同 |

**結論**：上週新客暴衝但 **0 compose**；本週新客回落仍 **0 compose**。g_post 有量（發文套件事件）≠ Mongo `ae_compose` 成功——產品主路仍未打通「註冊→首次生成」。

## 5. Tier A 主題卡注意力

| 指標 | 本週 | 上週 | 備註 |
|------|-----:|-----:|------|
| Mongo topic_open | **80** | 97 | 排除員工；含 guest |
| Mongo open_again | **5** | 7 | |
| Mongo open_users | **75** | 46 | unique 升 |
| Mongo return_7d | **2** | 0 | 開始有回訪苗頭 |
| GA4 topic_open／again | **21／12** | 8／5 | 與 Mongo 可對帳（口徑不同） |

證據：`2026-11-30_tier_a.json`、`2026-11-23_tier_a.json`。

## 6. 決策（暫沿用 yellow）

1. `hold_budget_small` — 不加薪；Ads 已自 17→12  
2. `investigate_signup_to_first_compose` — 漏斗仍斷在 compose  
3. `keep_value_first_topic_cards` — Tier A／g_post 顯示逛卡與發文意圖仍在  

**未** upsert production；Sheet／Looker 本輪未自動 push。

## 7. 產物清單

| 檔 | 狀態 |
|----|------|
| `2026-11-30_{counts,ga4,ga4_traffic,ads,funnel,tier_a,week_assembled,week_draft}.json` | ✅ |
| `2026-11-23_*`（對照週，含 funnel／tier_a） | ✅ |
| `ops_weekly_visual_2026-12-06.html`／`.png` | ✅ schema **v1.2**（橙／灰 WoW） |
| `2026-11-30_week_report.md` | ✅ 本檔 |
| production upsert | ⏳ 待 CEO 拍燈號 |

❌ 未改產品碼／i18n／按鈕／扣點。密鑰（`.env`／SA JSON）未進 Git。
