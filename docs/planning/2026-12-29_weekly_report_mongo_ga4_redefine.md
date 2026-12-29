# 週報定義重釐：Mongo 與 GA4

> **日期**：2026-12-29（星期二）  
> **性質**：週報口徑釐清、Mongo／GA4 修改建議。**2026-12-29 CEO「do all you suggest」後已在 `feature/v8-weekly-returning-vip` 改碼。**
> **產品成敗**：回頭客、VIP；已登入客戶使用習慣與回頭率是策略數據。  
> **後台規格表**：無獨立檔（**N/A**）  
> **產品碼**：2026-12-29 已在 `feature/v8-weekly-returning-vip` 改量測與週報腳本。未改 `generate_content`、產卡閘門、Credits 扣點、robots。

---

## 0. 本檔怎麼讀

1. 第 1 節：問題是什麼。
2. 第 2 節：現行週報每一欄真正在量什麼。
3. 第 3 節：2026-12-29 用 Python／GA4 重查的實數。
4. 第 4 節：業界口徑，報告應該怎麼定。
5. 第 5 節：建議鎖定的北星與四段報表。
6. 第 6～7 節：Mongo 與 GA4 詳細修改建議。
7. 第 8 節：週報腳本與文件。
8. 第 9 節：實作順序與明確不做。
9. 第 10 節：待 CEO 確認。

---

## 1. 問題已釐清

現行週報把四件不同的事寫在同一頁，再用 WoW 對減，所以 Mongo 與 GA4 看起來對不上。

- 有沒有人來：GA4 sessions／users
- 有沒有人用產品：Mongo 開卡、compose、登入
- 有沒有新客戶：Mongo 新帳
- 錢花得值不值：Ads、Stripe

合約其實已寫對方向：[`docs/marketing_analytics_ai_contract.md`](../marketing_analytics_ai_contract.md) 規定 **人＝Mongo**、**事件＝GA4**。問題是版面與漏斗仍把兩邊的數字並排，讓人以為它們應該相等。見 [`docs/marketing_alter_ego_ops_layout_spec.md`](../marketing_alter_ego_ops_layout_spec.md)。

12-24 之後開卡急速下降，與 Dashboard 只顯示當日卡、當日卡從 30 掉到僅剩幾張對得上。這是供給問題。但週報本身的定義問題更大：回頭客、登入、VIP 現在都量不準。

---

## 2. 現行週報定義

### 2.1 人與帳（Mongo）

| 欄位 | 真正在量什麼 | 不要讀成 |
|------|--------------|----------|
| `external_new_users` | 期間內新建、且不在員工名單的帳 | 網站註冊成功的有效新客 |
| `email_verified` | 新帳裡已驗證人數 | 已登入、已使用 |
| `last_login_at` | 帳號最後一次成功登入。註冊本身不寫入 | 「從未回來」；也不是本週登入次數 |
| `successful_generations` | 外部帳 compose 扣點次數 | GA4 `generate_post` |
| `valid_members` | 當週 compose 且有扣點的外部帳 | VIP 存量、付費客戶 |
| 漏斗腳本 | 只做「新帳 → compose」 | 完整客戶旅程 |

註冊路徑：[`backend/app/api/v1/auth.py`](../../backend/app/api/v1/auth.py) 註冊只建帳，不自動登入。密碼登入在 [`backend/app/services/auth_service.py`](../../backend/app/services/auth_service.py) 才 `update_last_login`；Google OAuth callback 也會更新 `last_login_at`。

### 2.2 來站與事件（GA4）

| 欄位 | 真正在量什麼 | 不要讀成 |
|------|--------------|----------|
| sessions／users／`first_visit` | 瀏覽器工作階段，含訪客 | 客戶數、註冊數 |
| `sign_up` | 前端事件。現況在註冊、密碼登入、Google 登入都會打，並觸發 Ads 轉換 | Mongo 新帳人數 |
| `login` | GA4 建議事件。**本站沒有在打** | — |
| `topic_open` | 正式站 gtag 事件 | Mongo 開卡次數 |
| `generate_post` | 全站 compose 事件，含 Tester | 外部 compose |

程式位置：[`frontend/src/stores/authStore.ts`](../../frontend/src/stores/authStore.ts)、[`frontend/src/pages/OAuthCallback.tsx`](../../frontend/src/pages/OAuthCallback.tsx)、[`frontend/src/lib/analytics.ts`](../../frontend/src/lib/analytics.ts)。GA4 目前沒有送 User-ID。

### 2.3 回訪（現況兩套都不完整）

| 名稱 | 真正在量什麼 | 不要讀成 |
|------|--------------|----------|
| Mongo `return_7d` | 同一個 browse id：本週有開卡，且前 7 日也開過卡 | 有沒有人再來網站；已登入客戶有沒有回來 |
| GA4 returning | 同一瀏覽器 cookie 以前來過。週報目前沒正式取 `newVsReturning` | Mongo 客戶回訪 |
| IP | **沒有**寫進 interactions，也沒有做回頭客統計 | 未登入回頭客 |

訪客 browse id 存在 `localStorage` 的 `ae_browse_id`，見 [`frontend/src/lib/topicBrowseLog.ts`](../../frontend/src/lib/topicBrowseLog.ts)。未登入開卡寫 `guest_*`，登入後改寫 `user.id`，同一人前後會斷成兩個人。

### 2.4 你舉的兩個例子，現在有沒有統計

**註冊之後登入**

- 沒有獨立統計。
- 現況只有：新帳數、`last_login` 是否為空、GA4 `/login` 落地次數。
- GA4 沒有 `login` 事件；現有 `sign_up` 把註冊與登入混在一起。

**沒登入但同一個 IP 算不算回頭客**

- 現在沒算，也不建議開始用 IP 算。
- IP 在隱私法上屬個人資料；共用網路也會誤判。
- 未登入回訪應繼續用第一方 browse id 或 GA4 cookie。

---

## 3. 2026-12-29 重查實數

期間以最近完整週 **2026-12-21～12-27** 為主，並對照上週。Mongo 用全庫掃描；GA4 用 Data API 重取。

### 3.1 Mongo

- 外部帳存量 **75**；曾經登入過的只有 **7**；2026-12 沒有任何外部 `last_login`。
- 12-21～27 新帳 **29**，全部 email 註冊、`language=en`、Google OAuth **0**；已驗證 **1**；這 29 人 `last_login` **0**。
- 註冊成功後畫面停在成功頁，要再去 `/login`。所以「註冊了但 last_login＝0」在現行程式是正常路徑。
- 12-21～27 開卡 **111**，全是 guest，111 人＝111 次；`return_7d` **0**。
- 12-14～20 開卡 **242**，同樣幾乎一人一次；`return_7d` **0**。
- 每日開卡：12-24＝**39**，12-25＝**1**，12-26～29 在重查當下為 **0**。最新一筆 `topic_open` 是 12-25 11:32 HKT。
- 每日產卡：12-24＝**30**，12-25＝**8**，12-26＝**2**，12-27＝**1**，12-28＝**1**。Dashboard 只列當日卡。

### 3.2 GA4

- 12-21～27：sessions **50**、users **50**、newUsers **50**、`first_visit` **50**、`newVsReturning` 只有 `new`。returning **0**。
- 同週 `/register` 落地 **2**，`sign_up` **0**，事件清單沒有 `login`。`topic_open` **10**。
- 12-14～20：users **35**、newUsers **33**、returning **2** 人／3 sessions；`sign_up` **1**；`topic_open` **18**。
- 12-07～13：returning **1**。
- `returningUsers` 不是 Data API 有效 metric，要用維度 `newVsReturning`。

### 3.3 為什麼看起來對不上

- Mongo 新帳 29 對 GA4 `sign_up` 0、`/register` 2：不是同一件事。
- Mongo 開卡 111 對 GA4 `topic_open` 10：一邊是站內 interactions，一邊是瀏覽器 gtag。
- 12-24 當日 Mongo 開卡 39，GA4 sessions 只有 6。
- GA4 該週 returning 0，與「幾乎沒有 cookie 回訪」同向；但仍不能拿來否定「已登入客戶回頭」，因為 GA4 根本分不出誰已登入。

這些差異要靠新定義讀，不能靠把兩邊湊成同一個數。

---

## 4. 業界口徑：報告應該怎麼定

- Google 把 `sign_up` 與 `login` 分成兩個建議事件：前者是第一次建帳，後者是之後每次登入。混在一起會讓註冊與回訪都失真。見 [GA4 recommended events](https://developers.google.com/analytics/devguides/collection/ga4/reference/events)。
- GA4 returning users 指「這個日期範圍內，以前已經有過 session 的人」，靠瀏覽器識別，不要求登入。見 [Understand user metrics](https://support.google.com/analytics/answer/12253918)。
- 跨工具對帳時，先寫清楚單位：事件、裝置、訪客、帳號、付費客戶。資料庫人數與 GA4 事件本來就可以同時正確、但不相等。
- 漏斗要數人，不要只數事件。
- 不用 IP 做跨日回頭客。

---

## 5. 建議鎖定的北星與四段報表

週報只回答四件事，每段一把尺：

1. **來站**：GA4 sessions、engaged、`newVsReturning`
2. **產品使用**：Mongo 開卡＋當日產卡數；GA4 `topic_open` 只作旁證
3. **客戶**：Mongo 新帳 → 驗證 → 登入 → 已登入開卡 → compose → 回訪 → VIP
4. **錢**：Ads、Stripe

禁止再用 Mongo 111 開卡去對 GA4 10 開卡，也禁止用 GA4 `sign_up` 對 Mongo 29 新帳。

北星改為兩條，不再把 Sign Up 當成功：

- **已登入週回訪率**：本週有登入或已登入開卡的外部帳，其中前 7／30 日也出現過的比例
- **VIP 留存**：付費或有效會員本週是否回來使用

訪客回訪仍要看，但只證明「店裡有沒有人再來」，不能代替客戶回頭。

### 5.1 客戶漏斗六關（每關數人）

- 新帳
- 已驗證
- 期間內曾登入
- 期間內開過卡的已登入帳
- 外部 compose
- valid member／VIP

breakpoint 改看最大掉關，不再只寫 `signup_to_first_compose`。29 個未驗證新帳不得寫成有效成長。

### 5.2 回頭率拆三層

- 來站回訪：GA4 returning users（含未登入）
- 開卡回訪：同一身份 7 日內再開卡；身份＝已登入 `user_id`，否則 guest／已 stitch 的 id
- 客戶回訪：外部帳本週有 `login` 或已登入開卡，且前 7／30 日也有

第三層才是成敗用的回頭客。

### 5.3 VIP 建議定義

VIP＝外部帳，且符合任一：

- 曾經 Stripe／ledger `purchase` 成功
- 或當週 `valid_members`（compose＋扣點）
- 或 role=`premium`

未付費但連續回訪的已登入客，另列「準 VIP／高回訪免費客」，不跟付費 VIP 混成一個數。

---

## 6. Mongo 詳細修改建議

不改資料庫連線邏輯，不改既有 API 路由結構。新增流水集合與週報讀法。[`backend/app/api/v1/auth.py`](../../backend/app/api/v1/auth.py) 屬受保護檔，改前先開備份分支。

### 6.1 新增 `auth_events`（登入／註冊 SoT）

每次成功就寫一筆，報告只出聚合、不出 email：

- `user_id`
- `event`：`register`｜`login`｜`verify_email`｜`oauth_login`
- `method`：`password`｜`google`
- `created_at`
- 可選 `browse_id`：登入當下的 `ae_browse_id`

寫入點：

- 密碼註冊成功：`auth.py` `register`
- 密碼登入成功：`auth_service.py` `login`
- Google 新建帳＋登入、Google 舊帳登入：OAuth callback
- 驗證成功：`verify_email`

`last_login_at` 保留，但週報登入人數改數 `auth_events`。`last_login_at` 會被之後登入蓋掉，不能當歷史週的登入次數。

### 6.2 訪客與帳號接起來

登入成功後，前端把 `ae_browse_id` 送給後端，寫入 `browse_links`：`guest_id`、`user_id`、`linked_at`。

之後週報算開卡與回訪時：

- 未登入：仍用 `guest_*`
- 已登入：用 `user_id`
- 同一週內先訪客開卡、後登入：合併成同一個客戶

不把歷史 guest 列改寫掉，只在統計時合併。

### 6.3 已登入客戶習慣（策略表）

新增週報腳本，例如 `scripts/marketing_period_signed_in.py`，只輸出無 PII 聚合：

- 本週登入外部帳數、登入次數、人均登入天數
- 本週已登入開卡人數／次數、再開第二張比例
- 本週已登入 compose、one-tap、扣點人數
- 活躍時段：HKT 小時分布（只出總數）
- 頻道偏好：五頻道開卡占比
- 新客首週：註冊後 1／7 日內有沒有登入、開卡、compose

這就是 sign in 客戶使用習慣。沒有 `auth_events` 與 user_id 開卡，這張表現在做不出來。

### 6.4 VIP 週報欄

- VIP 存量、本週新增 VIP
- VIP 本週登入人數、開卡人數、compose 人數
- VIP 7 日回頭率

### 6.5 新帳品質

週報固定出：

- 新帳、已驗證、註冊後 7 日內有登入
- `google_id` 有無、language
- 與 GA4 `/register`、`sign_up` 並列，但標「來源未對上不得當轉換」

若再出現整批未驗證、零登入新帳，直接當品質異常，不進成長。

### 6.6 供給欄

週報加每日產卡數與 `topics_today`。開卡 WoW 下降時先寫供給，再寫需求。

---

## 7. GA4 詳細修改建議

GA4 繼續當來站與前端事件尺，不當客戶人數尺。Measurement ID 不變。

### 7.1 拆事件

改 [`frontend/src/lib/analytics.ts`](../../frontend/src/lib/analytics.ts)：

- `sign_up`：只在真正新建帳時打。密碼註冊成功打一次；Google **第一次**建帳打一次。
- `login`：密碼登入成功、Google 舊帳再登入時打。帶 `method=password|google`。
- Ads 轉換只跟真正 `sign_up`。登入不得再打轉換，否則 Ads 會把回頭登入當新客。

觀察至少 7 日後，再決定 `login` 要不要升 Key event。Ads 優化仍不要改成 Sign Up。

### 7.2 登入後送 User-ID

登入成功後：

- `gtag('config', gaId, { user_id: mongoUserId })`
- 只送內部 id，不送 email、姓名
- 登出後清掉 user_id

這樣 GA4 才能做已登入 vs 訪客、已登入回訪、跨裝置。訪客階段仍靠 cookie，不靠 IP。

### 7.3 週報要新取的 GA4 欄

擴 [`scripts/marketing_period_fetch_ga4.py`](../../scripts/marketing_period_fetch_ga4.py) 與 traffic 腳本：

- `sign_up`、`login` 分開
- `newVsReturning` 的 users／sessions
- 可選：有 User-ID 的 active users（部署後才有）
- `topic_open` 繼續取，但報告註明 ≠ Mongo

### 7.4 後台設定（零改碼，但要做）

- Internal Traffic 篩選維持排除
- 確認 User-ID 報表身份
- Explore 留存 7／14／30，拆登入／未登入（User-ID 上線後）
- `login` 先不當 Ads 轉換

---

## 8. 週報與腳本要改什麼

改這些 SoT，不改產品扣點與產卡閘門：

- [`docs/marketing_analytics_ai_contract.md`](../marketing_analytics_ai_contract.md)
- [`docs/marketing_alter_ego_ops_layout_spec.md`](../marketing_alter_ego_ops_layout_spec.md)
- [`docs/marketing_weekly_ops_runbook.md`](../marketing_weekly_ops_runbook.md)
- [`docs/marketing_period_sheet_fields.md`](../marketing_period_sheet_fields.md)
- README 規則 18
- [`scripts/marketing_period_counts.py`](../../scripts/marketing_period_counts.py)
- [`scripts/marketing_period_funnel_signup_compose.py`](../../scripts/marketing_period_funnel_signup_compose.py)
- [`scripts/marketing_period_fetch_tier_a.py`](../../scripts/marketing_period_fetch_tier_a.py)
- [`scripts/marketing_period_fetch_ga4.py`](../../scripts/marketing_period_fetch_ga4.py)
- [`scripts/marketing_period_render_visual.py`](../../scripts/marketing_period_render_visual.py)

視覺鎖定 v1.2 可留，但第三列漏斗與第四列回訪必須換定義：回訪卡改為「客戶回訪／VIP 回訪」，訪客開卡回訪降為旁註。

規則 18 加必對項：`auth_events` 登入、已驗證、stitch 後開卡、VIP、GA4 `login`／`sign_up`／`newVsReturning`。Mongo KPI 仍不改成 GA4 數。

---

## 9. 建議實作順序與明確不做

### 9.1 順序

1. CEO 確認北星、VIP 定義、是否接受 User-ID（只送內部 id）。
2. 開 `feature/` 分支；改 `auth.py` 前先備份。不直改 `main`。
3. 先做 Mongo `auth_events`＋stitch＋週報腳本。沒有流水，回頭率仍算不準。
4. 再拆 GA4 `sign_up`／`login`、停掉登入觸發 Ads 轉換、加上 User-ID。
5. 最後改合約、視覺、規則 18，並用 Python 重跑 12-14 與 12-21 兩週作對照。舊週只能重算 Mongo 舊欄；`auth_events` 從上線日起才有，不回填假登入。
6. 門禁：`python scripts/audit_project_i18n.py --strict`、語言測試、`frontend` 目錄 `npm run build`。不改 `generate_content`、不改產卡閘門、不改 robots。

### 9.2 明確不做

- 不用 IP 建回頭客檔
- 不把 GA4 users 改成客戶數
- 不把 29 未驗證新帳寫成有效成長
- 不回填上線前的假 `login` 事件
- 不在未確認前改 Ads 轉換目標
- 不改資料庫連線邏輯、不改既有 API 路由結構

---

## 10. CEO 確認（2026-12-29）

使用者指示「do all you suggest」＝確認並授權本檔第 5～9 節：

- 北星改為：已登入回頭客＋VIP 留存
- VIP 用第 5.3 節定義
- GA4 User-ID 只送內部 id
- 拆 `sign_up`／`login`；Ads 轉換只跟真正 `sign_up`
- **仍不改** Ads 優化目標／預算；`login` 先不當 Key event
- 後台 User-ID 報表身份、Explore 留存：部署後由 CEO／GA4 後台確認（零改碼項）
