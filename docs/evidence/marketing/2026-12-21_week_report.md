# 行銷營運週報（2026-12-21～12-27）＋上週對照

> **撰寫**：2026-12-28（星期一）· Cursor Agent（週一標準窗）  
> **Mongo 對帳校正**：2026-12-28 12:32；**口徑校正**：2026-12-28 12:42（Internal／7-day return／sign_up 分開讀）  
> **Python 跨週重對**：2026-12-28 12:47（發現上週總池 47 不是 12-20 存量；應為 46）  
> **本週**：HKT 週一～週日 **2026-12-21～2026-12-27**（橙 This week）  
> **上週**：HKT **2026-12-14～2026-12-20**（灰 Last week）  
> **SoT**：[`docs/marketing_weekly_ops_runbook.md`](../../marketing_weekly_ops_runbook.md)、[`docs/marketing_alter_ego_ops_layout_spec.md`](../../marketing_alter_ego_ops_layout_spec.md)、[`README.md`](../../../README.md) 規則 18  
> **視覺**：[`ops_weekly_visual_2026-12-27.html`](./ops_weekly_visual_2026-12-27.html)／[`.png`](./ops_weekly_visual_2026-12-27.png)（橙／灰對照 · schema v1.2）  
> **Ads**：✅ `google_ads_api` **33.45／11／1712**（本機 refresh token `invalid_grant` 後已重授權；token 只寫 `.env`）

## 1. 期間／燈號／一句總結

| 項 | 值 |
|----|-----|
| period | week · **2026-12-21～2026-12-27** HKT |
| 對照上週 | **2026-12-14～2026-12-20** |
| env | production（草稿；**未** upsert） |
| provisional | **false** |
| traffic_light | **yellow**（沿用；待 CEO 確認） |
| funnel breakpoint | `signup_to_first_compose`（Mongo 外部新帳 **29**，compose **0**；有效跡象看已驗證 **1**） |
| 停損 | trailing30d Ads **159.98**／trailing90d **318.97**；未觸 Review（200 且新客 0）／Reassessment（600） |
| 12 月花費 | Ads **2026-12-01～12-27＝154.39**／60 點擊／8563 曝光。已超過先前「12 月勿超過 150」的希望值；**未**改預算 |

**一句（已校正）**：三套尺不可並讀成同一件事。Mongo 外部新帳 **29**（已驗證 **1**／未驗證 **28**）；GA4 `sign_up` **0**；開卡 7 日回訪 **0**。GA4 sessions **50**、`first_visit` **50**、users **50**，幾乎全是新訪客。本週 111 次開卡全是訪客，29 個新帳沒登入、沒開卡、沒 compose。有效外部新客最多先看 **1**。Ads **33.45／11／1712**。燈號維持黃燈、不加薪。本週 **未** upsert／Sheet。

## 1b. Mongo 對帳校正（必做）

對帳時間：2026-12-28 12:47。Python 重查 Mongo＋重取 GA4。本週 `credit_ledger` 全庫掃描：本期 ledger **0** 筆。Tier A 已再用 interactions 全庫掃描核對，與腳本一致。

| 對帳項 | 本週 | 上週 | 判定 |
|--------|-----:|-----:|------|
| Mongo 外部 compose（週報 KPI） | **0** | **0** | 維持；已排除 Tester／員工 |
| Mongo 全庫 compose | **0** | **11** | 上週＝GA4 g_post 11 |
| Mongo Tester／staff compose | **0** | **11** | 上週 12-14＝5、12-20＝6 |
| GA4 `generate_post`（g_post） | **0** | **11** | 本週與 Mongo 對齊；上週全是 Tester |
| Mongo 外部新帳 | **29** | **0** | 人數 SoT＝新建外部帳，≠ 有效新客 |
| 其中已驗證／未驗證 | **1／28** | — | 訂閱 new **1** 對上已驗證 1 |
| 新帳 last_login／錢包／開卡 | **0／0／0** | — | 註冊後未登入 |
| GA4 `sign_up` | **0** | **1** | 事件數；登入成功也會打；本週事件清單無此項 |
| 校正後讀法 | 新帳 29，有效先看 1 | Tester 自測 11 | 禁止把 29 寫成轉換回升 |

帳號：總 **77**＝外部 **75**＋內部 **2**。本週 one-tap pack **0**。歷史外部曾 compose 仍 **1** 人。  
跨週存量（Python 依 `created_at` 重算截至各週日）：12-13 止 **46** → 12-20 止 **46** → 本週新帳 **29** → 12-27 止 **75**。**46＋29＝75**。上週報告寫總池 **47**，是因為當時 `counts.py` 的 `external_total_users` 取**跑腳本当下**存量；12-21 10:24 重取數時，12-21 06:00 已有 1 筆新帳，被算進上週總池。合約定義是「截至 period_end」，上週 period_end 存量應為 **46**。2026-12-28 已把 `counts.py` 改成 period_end 存量；重跑後三週總池為 **46／46／75**。

新帳分布（HKT）：12-21＝4、12-22＝10、12-23＝7、12-24＝8；12-25～27＝**0**。29 筆皆 `language=en`、`status=active`。GA4 `/register` 只有 **2** 次瀏覽；另有 `/reset-password` **6**、`/forgot-password` **4**、`/login` **4**、`/verify-email` **2**（已去掉 token／電郵）。

## 1c. Internal／7-day return／sign_up（分開讀）

這三個數字看起來衝突，是因為它們不是同一把尺。2026-12-28 已重查。

| 名稱 | 真正在量什麼 | 本週 | 不要讀成 |
|------|--------------|-----:|----------|
| Mongo 內部 | 週報人數排除內部 **2** 帳 | 本週內部開卡 **0**、內部 compose **0** | GA4 Internal Traffic |
| GA4 Internal Traffic | 辦公室／家裡 **IP** 篩選 | Data API 讀不到 `trafficType`，sessions **50** 拆不開內部／外部 | Mongo 內部 2 帳 |
| Mongo 外部新帳 | 期間內新建、且不在 staff 名單的帳 | **29** | 29 個有效新客 |
| GA4 `sign_up` | 網站註冊成功會打；**登入成功也會打** | **0**（事件清單無此項） | 外部新客人數 |
| Tier A `return_7d` | 同一個 browse id：本週有開卡，且前 7 日也開過卡 | **0** | 有沒有人再來網站、或 29 新帳有沒有回來 |
| GA4 `first_visit` | 新瀏覽者 | **50** | Mongo 新帳 |

**對得上的部分**：`return_7d=0` 與 GA4 `first_visit=50`／users＝sessions＝50 一致，都指向「幾乎沒有回訪」。本週 111 次開卡全是 `guest_*`，111 人＝111 次。29 個新帳開卡 **0**，所以他們本來就不會進入 return_7d 分母。

**對不上的部分**：Mongo 新帳 **29** 對 GA4 `sign_up` **0**、`/register` 瀏覽 **2**、整週 page_view **52**。若 29 人在網站完成註冊，GA4 不該是 0。這 29 筆目前只能當資料庫新帳，不能當網站轉換。

## 2. KPI 本週 vs 上週（橙／灰）

| 指標 | 本週（橙） | 上週（灰） | WoW | 來源 |
|------|----------:|----------:|-----|------|
| sessions | **50** | 37 | ▲35.1% | GA4 traffic |
| engaged_sessions | **6** | 12 | ▼50% | GA4 |
| page_views | **52** | 69 | ▼24.6% | GA4 |
| GA4 total_users／first_visit | **50／50** | 35／— | ▲ | GA4（≠ Mongo 客戶） |
| external_new_users（Mongo 新帳） | **29** | 0 | 見 1c | Mongo 新建外部帳 |
| 其中 email_verified | **1** | — | 有效跡象 | Mongo |
| external_total_users（截至週日） | **75** | **46** | +29 | Mongo `created_at`；上週報告曾誤寫 47 |
| valid_members | **0** | 0 | flat | Mongo |
| successful_generations（compose） | **0** | 0 | flat | Mongo 外部 |
| email_subscribers_total／new | **12／1** | 11／0 | +1 | Mongo |
| ga4_sign_up | **0** | 1 | 見 1c | GA4 事件；≠ 新帳 |
| **ga4_generate_post（g_post）** | **0** | **11** | 上週＝Tester | GA4 必看；須對 Mongo |
| Mongo 全庫 compose | **0** | **11** | 對帳用 | Mongo |
| Mongo Tester compose | **0** | **11** | 對帳用 | Mongo |
| ga4_purchase | **0** | 0 | flat | GA4 |
| ga4_topic_open／again | **10／0** | 18／9 | ▼ | GA4 網頁事件 |
| Tier A topic_open | **111** | 242 | ▼54.1% | Mongo；本週全是 guest |
| Tier A open_again | **0** | 0 | flat | Mongo |
| Tier A open_users | **111** | 242 | ▼54.1% | Mongo |
| Tier A return_7d | **0** | 0 | flat | Mongo 開卡回訪，≠ 新帳回訪 |
| ads_spend_hkd／clicks／impr | **33.45／11／1712** | 71.38／18／3104 | 花費▼、點擊▼ | Ads API |
| revenue_usd | — | — | — | Stripe 無資料 |

## 3. 流量（本週 vs 上週）

### Medium（sessions）

| medium | 本週 | 上週 |
|--------|-----:|-----:|
| (none) | **38** | 14 |
| referral | **9** | 16 |
| organic | **3** | 7 |
| cpc | **0** | 0 |

**讀法**：direct／none 升成最大來源。Ads 本週花費 **33.45**、點擊 **11**，GA4 medium **仍無 cpc 列**——付費點擊與 GA4 工作階段繼續對不齊。organic **7→3**。engaged 只有 **6／50**。GA4 `first_visit=50`，與 return_7d＝0 同向：這週幾乎都是新訪客。GA4 Internal Traffic 這次拆不開。

### Landing（sessions；僅 Top 列，已去掉 query）

| Landing | 本週 | 佔 Top |
|---------|-----:|------:|
| `/dashboard` | **19** | — |
| `/reset-password` | **6** | — |
| `/forgot-password` | **4** | — |
| `/login` | **4** | — |
| `/privacy` | **2** | — |
| `/register` | **2** | — |
| `/verify-email` | **2** | — |
| `/topics/…` | **2** | — |
| `/language` | **0** | 0% |

`/register` 只有 2，對不上 Mongo 新帳 29。驗證／重設／登入頁有流量，但新帳本身沒有 last_login。上週 `/dashboard` **28**。GA4 landing 腳本只取 Top 10，本週 Top 合計 **41／50** sessions。

### Country／Device

| | 本週 | 上週（摘要） |
|--|------|-------------|
| Country Top | US **33**、China **8**、Japan **3**、Taiwan **3** | Japan／US 各 13；上週無 China 進 Top |
| Device | desktop **66%**（33）／mobile **34%**（17） | 上週偏手機 76%；本週翻成桌面 |

樣本仍小，國家／裝置只作學習訊號。

### 每日 sessions

| 日 | sessions | engaged |
|----|--------:|--------:|
| 12-21 | 16 | 1 |
| 12-22 | 2 | 1 |
| 12-23 | 15 | 2 |
| 12-24 | 6 | 1 |
| 12-25 | 4 | 0 |
| 12-26 | 4 | 1 |
| 12-27 | 3 | 0 |

## 4. 轉換／漏斗

| 項 | 本週 | 上週 |
|----|-----:|-----:|
| g_post（GA4 generate_post） | **0** | 11（校正：Tester 11） |
| Mongo 外部 compose | **0** | 0 |
| Mongo 全庫／Tester compose | **0／0** | 11／11 |
| Mongo 外部新帳 | **29** | 0 |
| 其中已驗證 | **1** | — |
| GA4 sign_up | **0** | 1 |
| GA4 `/register` 瀏覽 | **2** | — |
| 新帳 last_login／錢包／開卡 | **0／0／0** | — |
| new_without_compose | **29** | 0 |
| new_with_compose_in_period | **0** | 0 |
| external_ever_composed（funnel 腳本原值） | **0** | 0 |
| external_ever_composed（全庫掃描） | **1**（歷史；本週新帳仍 0 compose） | 1 |
| breakpoint | `signup_to_first_compose` | `none_or_n_a` |

**結論（已校正）**：漏斗腳本看到 29 個新帳、0 compose，所以 breakpoint 是 `signup_to_first_compose`。但這 29 筆未通過「網站註冊事件」對帳：GA4 sign_up＝0、`/register`＝2、未登入。有效轉換仍應看已驗證 **1**、compose **0**。上週 g_post 11 仍是 Tester 自測。funnel 腳本讀 `created_at`；歷史 ever composed 以全庫掃描＝**1**。2026-12-28 12:47 重查：上週 ledger 運算子查詢＝全庫掃描＝11，本週兩者皆 0。本週 compose KPI 仍 **0**。

## 5. Tier A 主題卡注意力

| 指標 | 本週 | 上週 | 備註 |
|------|-----:|-----:|------|
| Mongo topic_open | **111** | 242 | 排除員工；本週 111 全是 guest |
| Mongo open_again | **0** | 0 | 連續兩週再開為 0 |
| Mongo open_users | **111** | 242 | 本週 users＝opens＝一人一次 |
| Mongo return_7d | **0** | 0 | 開卡回訪；29 新帳不在此分母 |
| 內部開卡（已排除） | **0** | 前 7 日曾有內部開卡 11 | 不進 Tier A |
| 新帳開卡 | **0** | — | 29 新帳沒開卡 |
| GA4 topic_open／again | **10／0** | 18／9 | 與 Mongo 口徑不同 |

證據：`2026-12-21_tier_a.json`、`2026-12-14_tier_a.json`。  
**讀法**：開卡腰斬；全是訪客一人一次。return_7d＝0 表示沒有同一個開卡 id 在前 7 日也來過，**不是**在說 29 個新帳有沒有回訪——他們根本沒開卡。GA4 開卡也降。

## 6. 決策（暫沿用 yellow）

1. `hold_budget_small` — 不加薪；本週 Ads **33.45**。12 月 1～27 已 **154.39**，超過先前 150 希望值；今天 12-28 仍可能再花，先觀察、不改預算，除非你拍板停或降。  
2. `investigate_signup_to_first_compose` — 先查 29 筆新帳來源／驗證信；GA4 沒有對應 sign_up。勿把 29 當有效成長。有效先看已驗證 1、compose 0。  
3. `watch_compose_after_pr128` — 外部 Mongo compose 仍 0；g_post 本週 0，上週 11 仍是 Tester。  

production **未** upsert（燈號 yellow 沿用，待 CEO 確認）。Sheet 本輪未寫。

## 7. 產物清單

| 檔 | 狀態 |
|----|------|
| `2026-12-21_{counts,ga4,ga4_traffic,ads,funnel,tier_a,week_assembled,week_draft}.json` | ✅ 2026-12-28 取數；Ads 重授權後 API PASS。歷史 JSON 的上週 `external_total_users=47` 不改檔；報告已改用 period_end **46** |
| Mongo 對帳校正 | ✅ 外部／全庫／Tester compose 皆 0；新帳 29＝已驗證 1＋未驗證 28 |
| Internal／return_7d／sign_up 口徑校正 | ✅ 2026-12-28 12:42 重查後寫入 §1c |
| Python 跨週重對 | ✅ 2026-12-28 12:47：上週 period_end 存量 **46** 不是 47；46＋29＝75。GA4 三週重取與報告事件數一致；`/register` 本週 2、上週 0 |
| `2026-12-14_*`（對照週） | ✅ 上週 g_post 11＝Tester compose 11 |
| `ops_weekly_visual_2026-12-27.html`／`.png` | ✅ schema **v1.2**；新帳／sign_up／return_7d 卡已改註；頁尾補跨週存量 46＋29＝75 |
| `2026-12-21_week_report.md` | ✅ 本檔（已校正） |
| production upsert | ⏳ 未寫；待 CEO 拍燈號 |
| Sheet push | ⏳ 本輪未寫 |

❌ 未改產品碼／i18n／按鈕／扣點／Ads 預算。密鑰（`.env`／SA JSON）未進 Git。GA4 證據已去掉 reset／verify token。
