# 行銷營運週報（2026-12-07～12-13）＋上週對照

> **撰寫**：2026-12-14（星期一）· Cursor Agent（週一標準窗）  
> **本週**：HKT 週一～週日 **2026-12-07～2026-12-13**（橙 This week）  
> **上週**：HKT **2026-11-30～2026-12-06**（灰 Last week）  
> **SoT**：[`docs/marketing_weekly_ops_runbook.md`](../../marketing_weekly_ops_runbook.md)、[`docs/marketing_alter_ego_ops_layout_spec.md`](../../marketing_alter_ego_ops_layout_spec.md)  
> **視覺**：[`ops_weekly_visual_2026-12-13.html`](./ops_weekly_visual_2026-12-13.html)（橙／灰對照 · schema v1.2）  
> **Ads**：✅ 2026-12-14 OAuth 重授權後 API **PASS**（`google_ads_api`）→ **39.44／17／3288**

## 1. 期間／燈號／一句總結

| 項 | 值 |
|----|-----|
| period | week · **2026-12-07～2026-12-13** HKT |
| 對照上週 | **2026-11-30～2026-12-06** |
| env | production（草稿；**未** upsert） |
| provisional | **false** |
| traffic_light | **yellow**（草稿建議；待 CEO 拍板） |
| funnel breakpoint | `none_or_n_a`（本週外部新客 **0**） |
| 停損 | trailing30d Ads 見 draft `stop_review_flags`；**未**觸 Review／Reassessment（門檻 200／600） |

**一句**：流量微平（sessions **34←35**、engaged **10←13**）；page_views 大降 **45←107**；Mongo 新客 **0**（總池仍 **46**）、compose 連續 **0**；g_post **3←7**；Tier A open **240←80**／users **180**；Ads **39.44／17／3288**（花費↑、點擊持平、曝光↑）。維持黃燈、不加薪。

## 2. KPI 本週 vs 上週（橙／灰）

| 指標 | 本週（橙） | 上週（灰） | WoW | 來源 |
|------|----------:|----------:|-----|------|
| sessions | **34** | 35 | ▼2.9% | GA4 traffic |
| engaged_sessions | **10** | 13 | ▼23% | GA4 |
| page_views | **45** | 107 | ▼58% | GA4 |
| external_new_users | **0** | 5 | ▼100% | Mongo |
| external_total_users | **46** | 46 | flat | Mongo |
| valid_members | **0** | 0 | flat | Mongo |
| successful_generations（compose） | **0** | 0 | flat | Mongo |
| email_subscribers_total／new | **11／0** | 11／1 | new↓ | Mongo |
| ga4_sign_up | **0** | 3 | ▼ | GA4（≠ 外部新客） |
| **ga4_generate_post（g_post）** | **3** | **7** | ▼57% | GA4 必看 |
| ga4_purchase | **0** | 0 | flat | GA4 |
| ga4_topic_open／again | **12／3** | 21／12 | ▼ | GA4 網頁事件 |
| Tier A topic_open | **240** | 80 | ▲200% | Mongo |
| Tier A open_again | **21** | 5 | ▲ | Mongo |
| Tier A open_users | **180** | 75 | ▲140% | Mongo |
| Tier A return_7d | **1** | 2 | ▼ | Mongo |
| ads_spend_hkd／clicks／impr | **39.44／17／3288** | 11.97／17／496 | 花費▲、impr▲ | Ads API |
| revenue_usd | — | — | — | Stripe 無資料 |

## 3. 流量（本週 vs 上週）

### Medium（sessions）

| medium | 本週 | 上週 |
|--------|-----:|-----:|
| (none) | **18** | 16 |
| referral | **11** | 19 |
| organic | **3** | 0 |
| cpc | **2** | 0 |

**讀法**：direct 仍最大；referral 回落；organic／cpc 各有少量 sessions（cpc **2**；Ads 花費 **39.44**、點擊 **17**、曝光 **3288**）。

### Landing（sessions）

| Landing | 本週 | 佔本週 |
|---------|-----:|------:|
| `/dashboard` | **23** | 68% |
| `/topics/…` | **7** | 21% |
| `/en`／`/login`／tab 深鏈 | 其餘 | — |
| `/language` | **0** | 0% |

落地持續偏 Dashboard（訪客入口改版訊號延續）。

### Country／Device

| | 本週 | 上週（摘要） |
|--|------|-------------|
| Country Top | Japan **10**、US **10**、CN **6**、TW **5**、HK **3** | Japan 主導；本週 US 並列 |
| Device | mobile **74%**（25）／desktop **24%**（8）／tablet 1 | 仍偏手機 |

## 4. 轉換／漏斗

| 項 | 本週 | 上週 |
|----|-----:|-----:|
| g_post（GA4 generate_post） | **3** | 7 |
| Mongo compose | **0** | 0 |
| external_new_in_period | **0** | 5 |
| new_without_compose | **0** | 5 |
| new_with_compose_in_period | **0** | 0 |
| breakpoint | `none_or_n_a` | `signup_to_first_compose` |

**結論（2026-12-21 Mongo 對帳校正）**：本週無外部新客 → 漏斗無「新客→compose」斷點可量。Mongo 外部 compose **0** 維持。g_post **3**＝Mongo 全庫／Tester compose **3**（12-09），屬 Tester 自測，**不是**外部轉換。

## 5. Tier A 主題卡注意力

| 指標 | 本週 | 上週 | 備註 |
|------|-----:|-----:|------|
| Mongo topic_open | **240** | 80 | 排除員工；含 guest |
| Mongo open_again | **21** | 5 | |
| Mongo open_users | **180** | 75 | unique 明顯升 |
| Mongo return_7d | **1** | 2 | |
| GA4 topic_open／again | **12／3** | 21／12 | 與 Mongo 口徑不同（GA4 事件／篩選） |

證據：`2026-12-07_tier_a.json`、`2026-11-30_tier_a.json`。  
**讀法**：站內開卡熱度升（Select shop 30／靈感等產品動作可能有關）；GA4 網頁事件本週反而下降——對帳時勿把兩者當同一分母。

## 6. 決策（暫沿用 yellow）

1. `hold_budget_small` — 不加薪；本週 Ads **39.44**（上週 11.97）花費升、點擊持平 17，先觀察勿加碼  
2. `investigate_signup_to_first_compose` — 存量仍 0 compose  
3. `keep_value_first_topic_cards` — Tier A 升支持逛卡價值優先  

**未** upsert production；Sheet／Looker 本輪未 push（待 CEO 拍燈號）。

## 7. 產物清單

| 檔 | 狀態 |
|----|------|
| `2026-12-07_{counts,ga4,ga4_traffic,funnel,tier_a,week_assembled,week_draft}.json` | ✅（Ads 已寫入 draft／assembled） |
| `2026-12-07_ads.json` | ✅ `google_ads_api` **39.44／17／3288** |
| `2026-11-30_*`（對照週） | ✅ 既有 |
| `ops_weekly_visual_2026-12-13.html`／`.png` | ✅ schema **v1.2**（含 Ads） |
| `2026-12-07_week_report.md` | ✅ 本檔 |
| production upsert／Sheet push | ⏳ 待 CEO 燈號 |

❌ 未改產品碼／i18n／按鈕／扣點。密鑰（`.env`／SA JSON）未進 Git。
