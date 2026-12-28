# 行銷營運週報（2026-12-14～12-20）＋上週對照

> **撰寫**：2026-12-21（星期一）· Cursor Agent（週一標準窗；10:24 重取數核對）  
> **Mongo 對帳校正**：2026-12-21 11:36 後（規則：報告產出後必須再對 Mongo，再校正解讀）  
> **Python 跨週重對**：2026-12-28 12:47。本週 period_end（12-20）外部存量應為 **46**，不是當時 `counts.py` 寫的 **47**。  
> **本週**：HKT 週一～週日 **2026-12-14～2026-12-20**（橙 This week）  
> **上週**：HKT **2026-12-07～2026-12-13**（灰 Last week）  
> **SoT**：[`docs/marketing_weekly_ops_runbook.md`](../../marketing_weekly_ops_runbook.md)、[`docs/marketing_alter_ego_ops_layout_spec.md`](../../marketing_alter_ego_ops_layout_spec.md)、[`README.md`](../../../README.md) 規則 18  
> **視覺**：[`ops_weekly_visual_2026-12-20.html`](./ops_weekly_visual_2026-12-20.html)／[`.png`](./ops_weekly_visual_2026-12-20.png)（橙／灰對照 · schema v1.2）  
> **Ads**：✅ `google_ads_api` **71.38／18／3104**（2026-12-21 重取數與管線一致）

## 1. 期間／燈號／一句總結

| 項 | 值 |
|----|-----|
| period | week · **2026-12-14～2026-12-20** HKT |
| 對照上週 | **2026-12-07～2026-12-13** |
| env | production（**已** upsert 2026-12-21 01:17） |
| provisional | **false** |
| traffic_light | **yellow**（沿用；待 CEO 確認） |
| funnel breakpoint | `none_or_n_a`（本週外部新客 **0**） |
| 停損 | trailing30d Ads **71.38**／trailing90d **138.13**；未觸 Review／Reassessment |

**一句（已校正）**：流量回升（sessions **37←34**、engaged **12←10**、page_views **69←45**）；Mongo 外部新客仍 **0**、截至 12-20 總池 **46**、外部 compose 連續 **0**。GA4 g_post **11←3** 已對上 Mongo 全庫 compose **11←3**，且全部是 Tester 自測，**不是**外部轉換回升。GA4 sign_up **1** 亦不可當外部新客。Tier A open **242←240**／users **242←180**，open_again／return_7d 為 **0**。Ads **71.38**（點擊 18）。維持黃燈、不加薪。Sheet 寫入失敗（OAuth 400）。

## 1b. Mongo 對帳校正（必做）

對帳時間：2026-12-21；2026-12-28 再用 Python 重對。外部 compose 仍 0。舊稿總池 47 來自當時 `counts.py` 當下存量；period_end 應為 46。

| 對帳項 | 本週 | 上週 | 判定 |
|--------|-----:|-----:|------|
| Mongo 外部 compose（週報 KPI） | **0** | **0** | 維持；已排除 Tester／員工 |
| Mongo 全庫 compose | **11** | **3** |＝GA4 g_post |
| Mongo Tester compose | **11** | **3** | 本週 12-14＝5、12-20＝6；上週 12-09＝3 |
| GA4 `generate_post`（g_post） | **11** | **3** | 全站事件；**含 Tester** |
| 校正後讀法 | Tester 自測 11 | Tester 自測 3 | **禁止**把 g_post WoW 當外部轉換 |

帳號（截至 12-20）：外部 **46**＋內部 **2**。外部池不含 tester／admin。本週 one-tap pack **0**。  
**2026-12-28 Python 重對**：當時 `counts.py` 的總池是跑腳本**當下**人數，不是 period_end。12-21 10:24 重取時已含 12-21 06:00 那 1 筆新帳，所以當時 JSON／舊報告寫 **47**。12-14～20 新客仍是 **0**；46＋0＝46。下週 46＋29＝75。腳本已改為 period_end 存量，重跑本週 counts＝**46**。

## 2. KPI 本週 vs 上週（橙／灰）

| 指標 | 本週（橙） | 上週（灰） | WoW | 來源 |
|------|----------:|----------:|-----|------|
| sessions | **37** | 34 | ▲8.8% | GA4 traffic |
| engaged_sessions | **12** | 10 | ▲20% | GA4 |
| page_views | **69** | 45 | ▲53% | GA4 |
| external_new_users | **0** | 0 | flat | Mongo |
| external_total_users（截至週日） | **46** | 46 | flat | Mongo `created_at`；舊稿 47 含 12-21 重取時的 1 筆跨週新帳 |
| valid_members | **0** | 0 | flat | Mongo |
| successful_generations（compose） | **0** | 0 | flat | Mongo 外部 |
| email_subscribers_total／new | **11／0** | 11／0 | flat | Mongo |
| ga4_sign_up | **1** | 0 | 見校正 | GA4（≠ 外部新客；登入也會打） |
| **ga4_generate_post（g_post）** | **11** | **3** | 事件數 ▲；**校正＝Tester 自測** | GA4 必看；須對 Mongo |
| Mongo 全庫 compose | **11** | **3** | 對帳用 | Mongo（含 Tester） |
| Mongo Tester compose | **11** | **3** | 對帳用 | Mongo |
| ga4_purchase | **0** | 0 | flat | GA4 |
| ga4_topic_open／again | **18／9** | 12／3 | ▲ | GA4 網頁事件 |
| Tier A topic_open | **242** | 240 | ▲0.8% | Mongo |
| Tier A open_again | **0** | 21 | ▼ | Mongo |
| Tier A open_users | **242** | 180 | ▲34% | Mongo |
| Tier A return_7d | **0** | 1 | ▼ | Mongo |
| ads_spend_hkd／clicks／impr | **71.38／18／3104** | 39.44／17／3288 | 花費▲、impr▼ | Ads API |
| revenue_usd | — | — | — | Stripe 無資料 |

## 3. 流量（本週 vs 上週）

### Medium（sessions）

| medium | 本週 | 上週 |
|--------|-----:|-----:|
| referral | **16** | 11 |
| (none) | **14** | 18 |
| organic | **7** | 3 |
| (not set) | **1** | 0 |
| cpc | **0** | 2 |

**讀法**：referral 回升成最大來源；organic **3→7**。Ads 本週花費 **71.38**、點擊 **18**，但 GA4 medium **無 cpc 列**（上週 cpc sessions **2**）——付費點擊與 GA4 工作階段對不齊，勿把 Ads clicks 當 sessions。

### Landing（sessions）

| Landing | 本週 | 佔本週 |
|---------|-----:|------:|
| `/dashboard` | **28** | 76% |
| `/topics/…` | **6** | 16% |
| `/welcome` | **2** | 5% |
| `/en`／空 path | 其餘 | — |
| `/language` | **0** | 0% |

落地持續偏 Dashboard。

### Country／Device

| | 本週 | 上週（摘要） |
|--|------|-------------|
| Country Top | Japan **13**、US **13**、TW **5**、HK **4** | Japan／US 各 10；本週無 CN 進 Top |
| Device | mobile **76%**（28）／desktop **22%**（8）／tablet 1 | 仍偏手機 |

## 4. 轉換／漏斗

| 項 | 本週 | 上週 |
|----|-----:|-----:|
| g_post（GA4 generate_post） | **11**（校正：Tester 11） | 3（校正：Tester 3） |
| Mongo 外部 compose | **0** | 0 |
| Mongo 全庫／Tester compose | **11／11** | 3／3 |
| external_new_in_period | **0** | 0 |
| new_without_compose | **0** | 0 |
| new_with_compose_in_period | **0** | 0 |
| external_ever_composed（funnel 腳本原值） | **0** | 0 |
| external_ever_composed（timestamp 重算） | **1**（歷史；本週新客仍 0） | — |
| breakpoint | `none_or_n_a` | `none_or_n_a` |

**結論（已校正）**：連續兩週無外部新客；本週外部 compose 仍 **0**。g_post **11** 與 Mongo 全庫／Tester compose **11** 對齊，屬內部自測，**不能**解讀成外部發文回升。GA4 sign_up **1** 發生在 12-14、香港 desktop，Mongo 新客仍 **0**。漏斗腳本讀 `created_at`，ledger 實際欄位是 `timestamp`，故原 JSON 的 ever composed＝0 不準；用 timestamp 重算，歷史上有 **1** 個外部用戶 compose 過。本週新客仍 0，不改本週 compose KPI。

## 5. Tier A 主題卡注意力

| 指標 | 本週 | 上週 | 備註 |
|------|-----:|-----:|------|
| Mongo topic_open | **242** | 240 | 排除員工；含 guest |
| Mongo open_again | **0** | 21 | 再開卡歸零 |
| Mongo open_users | **242** | 180 | unique 升；本週 users＝opens |
| Mongo return_7d | **0** | 1 | |
| GA4 topic_open／again | **18／9** | 12／3 | 與 Mongo 口徑不同 |

證據：`2026-12-14_tier_a.json`、`2026-12-07_tier_a.json`。  
**讀法**：開卡次數持平偏升、unique 升；但「再開／回訪」本週為 0。GA4 網頁事件反而上升——對帳時勿把兩者當同一分母。

## 6. 決策（暫沿用 yellow）

1. `hold_budget_small` — 不加薪；Ads 花費 **39.44→71.38**、點擊僅 +1，先觀察勿加碼  
2. `investigate_signup_to_first_compose` — 外部存量本週仍 0 compose  
3. `watch_compose_after_pr128` — **不得**再用 g_post 11 當外部 compose 回升依據；外部 Mongo compose 仍 0  

production **已** upsert（2026-12-21 01:17；燈號 yellow 沿用，待 CEO 確認）。本輪只校正報告解讀，**未**重 upsert。原生 Sheet 寫入失敗（OAuth HTTP 400）；**不**虛報 Sheet 已更新。

## 7. 產物清單

| 檔 | 狀態 |
|----|------|
| `2026-12-14_{counts,ga4,ga4_traffic,ads,funnel,tier_a,week_assembled,week_draft,week_upsert}.json` | ✅ 2026-12-21 重取數。JSON `external_total_users=47` 保留原取數；報告已改 period_end **46** |
| Mongo 對帳校正 | ✅ 2026-12-21：外部 compose 0；全庫／Tester 11；g_post 11＝Tester |
| Python 跨週重對 | ✅ 2026-12-28：12-20 存量 **46**；46＋0＝46；下週 46＋29＝75 |
| `2026-12-07_*`（對照週） | ✅ 上週 g_post 3＝Tester compose 3 |
| `ops_weekly_visual_2026-12-20.html`／`.png` | ✅ schema **v1.2**；g_post 卡已加校正註 |
| `2026-12-14_week_report.md` | ✅ 本檔（已校正） |
| production upsert | ✅ 2026-12-21 01:17（未因校正重寫） |
| Sheet push | ⚠️ OAuth HTTP 400，待重授權 |

❌ 未改產品碼／i18n／按鈕／扣點。密鑰（`.env`／SA JSON）未進 Git。
