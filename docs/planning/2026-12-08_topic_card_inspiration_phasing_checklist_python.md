# Topic Card 靈感／選題引擎 — 原子化 Phasing ＋ Checklist ＋ Python 門禁

> **日期**：2026-12-08（星期二 · HKT）  
> **性質**：改碼執行 SoT（Checklist 收貨）；**未過寫碼前閘門禁止改產品碼**  
> **策略 SoT**：[`2026-12-08_topic_card_gen_po_editorial_strategy.md`](./2026-12-08_topic_card_gen_po_editorial_strategy.md)（§0 改正總表）  
> **對照**：Select shop [`2026-12-01_select_shop_phasing_checklist_python.md`](./2026-12-01_select_shop_phasing_checklist_python.md) · README 規則 8／13／17／19 · [`開發人員必讀規則.md`](../../開發人員必讀規則.md) · 架構表 v8  
> **雙管線鐵律**：凡改「主題卡選題／評分／靈感分析／搜尋證據」→ **公眾卡（Select shop／Dashboard／Welcome／TopicDetail）與我的頻道卡（MC／`channel_collector`）必須同輪盤點**，禁止只改一邊。  
> **後台規格表**：無（**N/A**）

---

## 0. 兩件事前必做（擋改碼）

### 0.A 網站現況凍結 → 獨立進 Git（可還原）

> **預設範圍（安全）**：設定＋管線快照＋正式域 robots／health 文字證據（**不含**會員個資／憑證）。  
> **可選**：Mongo 公眾 topics 去個資匯出；MC 相關 collections 另開、嚴去個資。未拍板前 **不做** 全庫 dump。

**原子步驟**
1. 建目錄 `docs/evidence/freeze/2026-12-08_pre_inspiration/`。  
2. 複製／歸檔當下 SoT 設定：  
   - `backend/config/topic_generation.yaml`  
   - `backend/app/config/feed_roles.py`（或 hash＋關鍵 `DEFAULT_ROLE_DISTRIBUTION` 摘錄）  
   - `backend/config/rss_license_status.yaml`（若有）  
   - 產卡相關檔路徑清單（collector／publish_gate／post_scan／channel_collector／my_channel）  
3. 正式域證據（curl 原文入檔）：  
   - `www`／`api` `robots.txt`＋回應標頭（尤其 `x-robots-tag`）  
   - `/health` 摘要（database／cost_controls／topic_pipeline_version）  
4. Git tag 建議：`freeze/pre-topic-inspiration-2026-12-08`（打在本文件＋證據 commit 上）。  
5. 工作記錄頂部一句：凍結路徑＋tag。

**Checklist**
- [x] `docs/evidence/freeze/2026-12-08_pre_inspiration/` 已建且含 yaml／roles 快照  
- [x] `robots_www.txt`／`robots_api.txt`／`robots_headers.md` 已入庫  
- [x] `health.json`（或摘錄）已入庫  
- [x] 路徑清單 `PIPELINE_PATHS.md`（公眾＋MC）已入庫  
- [x] Git tag 或至少可還原 commit 已推遠端（`freeze/pre-topic-inspiration-2026-12-08` @ `41db366`） 
- [x] **未**把 `.env`／SA JSON／refresh token 寫進 Git  

**指令（凍結時執行）**
```bash
mkdir -p docs/evidence/freeze/2026-12-08_pre_inspiration
cp backend/config/topic_generation.yaml docs/evidence/freeze/2026-12-08_pre_inspiration/
curl -sS https://www.ai-alterego.com/robots.txt | tee docs/evidence/freeze/2026-12-08_pre_inspiration/robots_www.txt
curl -sSI https://www.ai-alterego.com/robots.txt | tee docs/evidence/freeze/2026-12-08_pre_inspiration/robots_www_headers.txt
curl -sS https://api.ai-alterego.com/robots.txt | tee docs/evidence/freeze/2026-12-08_pre_inspiration/robots_api.txt
curl -sSI https://api.ai-alterego.com/robots.txt | tee docs/evidence/freeze/2026-12-08_pre_inspiration/robots_api_headers.txt
curl -sS https://api.ai-alterego.com/health | tee docs/evidence/freeze/2026-12-08_pre_inspiration/health.json
# 可選 tag：
# git tag freeze/pre-topic-inspiration-2026-12-08 && git push origin freeze/pre-topic-inspiration-2026-12-08
```

**2026-12-08 即時基線（寫本檔時 curl）**
- www：`Allow: /`＋`Sitemap: https://www.ai-alterego.com/sitemap.xml`  
- api：`Allow: /`＋標頭 `x-robots-tag: noindex, nofollow`（預期；**勿改**）

---

### 0.B Google Search／GSC 零影響

**鐵律（全程）**
- **禁止**改：`robots.txt` 程式／靜態、`RobotsTagMiddleware`、`sitemap`、noindex 策略、Welcome／Dashboard 對外可索引路由結構（除非獨立 SEO PR 且 CEO 明示）。  
- 本專案靈感／選題工作 **只動** 產卡選品權重、評分、詳情分析層、MC 收集偏好；**不動**爬蟲可見殼。  
- 每 Phase 結束必跑下方 GSC 複核 curl；與凍結檔 diff＝空才可勾。

**Checklist**
- [x] 本輪 diff **不含** robots／sitemap／middleware noindex（僅證據檔）  
- [x] `curl` www／api robots 與凍結檔一致（P0 寫入時）  
- [x] 工作記錄註「GSC／robots 零動」  

```bash
diff -u docs/evidence/freeze/2026-12-08_pre_inspiration/robots_www.txt <(curl -sS https://www.ai-alterego.com/robots.txt)
curl -sSI https://api.ai-alterego.com/robots.txt | tr -d '\r' | grep -i robots
```

---

## 1. 寫碼前閘門（README／兼容／雙管線）

### 1.1 README／必讀對齊

| 項 | 要求 |
|----|------|
| 開發人員必讀規則 | 0／5／17／19 已讀；規則 19：`generate_content: false` |
| README | 規則 3／4／6／8／13／14／17；禁 Mock；禁硬編碼 |
| Git | 非 main；`cursor/*-c792`＋PR；改核心 API 前備份分支 |
| 原子化 | **一 Phase 一事**；未過門禁不進下一 Phase、不虛報 PASS |
| 日期 SoT | 工作記錄；日曆禁推斷星期 |

### 1.2 雙管線兼容盤點（公眾 × 我的頻道）

| 層 | 公眾卡（Public／Select shop） | 我的頻道卡（MC） | 改碼約束 |
|----|------------------------------|-----------------|----------|
| 收集器 | `TopicCollector`＋`topic_generation.yaml`＋`feed_roles` | `channel_collector`＋頻道 `selected_feeds` | 評分／靈感若共享模組須雙呼叫點；禁止只 hook 公眾 |
| 日額／開關 | 五×6＝30；`generate_content=false` | 每頻道收集上限既有；不佔公眾 30 | 禁改 MC 扣點語意；禁開公眾自動長文 |
| 閘門 | publish_gate／post_scan／boilerplate | MC 自有路徑（歷史：不經部分公眾 bug） | **不改閘門閾值語意**除非獨立 Phase＋測試 |
| API | `/api/v1/topics*`、Welcome／Dashboard | `/api/v1/channels*`、`/api/v1/my-channel/*` | 不加破壞性欄位；新欄 optional |
| 前端 | Dashboard tabs、Welcome、TopicDetail | CreateChannel／MyChannel feed／詳情若共用 TopicDetail | i18n／testid／版面鐵律兩端都查 |
| 分析層 | 詳情靈感區塊 | MC 卡進詳情／解鎖後同一詳情 | **同一分析契約**；路由兩邊都要能取 |
| 文字 | 五頻道顯示名三語 | `channels.category.*` 等同對齊 | 只 `t()`；zh-TW／en／ja |
| 按鈕 | 既有 dashboard／topic／one-tap testid | channels／assist／my-channel testid | 新鈕必寫按鈕架構表＋testid |
| 版面 | Welcome `max-w-md md:max-w-4xl`；`object-top` | 不回退既有 MC 版面 | 禁為靈感層打爆 RWD |

### 1.3 文字／按鈕／版面統一性

- 顯示名：時尚美妝／健康飲食／AI 科技趨勢／亞洲娛樂／環球股市（三語已定案，**勿另造別名**）。  
- 禁硬編碼使用者可見字。  
- 新 UI 文案先加 i18n 三語再掛元件。  
- 品牌／版面：不改 Welcome Hero 結構；靈感層塞 TopicDetail 既有資訊架構。

### 1.3b 內頁字體／色彩（對齊現網 TopicDetail · 2026-12-08 複核）

> SoT：[`品牌設計規範.md`](../../品牌設計規範.md)＋實際 [`TopicDetail.tsx`](../../frontend/src/pages/TopicDetail.tsx)／[`OneTapPostPanel.tsx`](../../frontend/src/components/features/OneTapPostPanel.tsx)／[`tailwind.config.js`](../../frontend/tailwind.config.js)。

| 項目 | 要求（內頁必須跟） |
|------|-------------------|
| 頁面底 | `bg-[#FAF9F7]`（奶白）；dark：`dark:bg-gray-900` |
| 標題字 | `font-display`＝**Cormorant Garamond**；TopicDetail h1 現況 `text-2xl sm:text-3xl font-bold font-display text-gray-900` |
| 內文／標籤／按鈕字 | `font-sans`＝**Montserrat** |
| 分類 pill | `bg-primary/10 text-primary`；`primary`＝`#6366F1`（indigo） |
| 卡片容器 | `bg-white`＋`rounded-2xl`＋`border-gray-100`／`shadow-sm` |
| 一鍵主 CTA | **凍結既有**：`from-purple-600 to-indigo-600` 漸層；hint 區 `purple-50`／`text-purple-900` |
| 次要文字 | `text-gray-500`／`text-gray-400`；正文 `text-gray-700` |
| 靈感分析層 | **跟內頁同一套**：白卡＋灰邊＋display 小標＋sans 短句；強調色用 `primary`／既有 purple，**禁止**另開螢光／新主色／Inter（Inter 僅 Welcome `font-price`） |
| 圖文列 | 縮圖 `rounded-xl`；勿用與 One-tap 搶戲的巨型色塊 |

**Checklist（P4 UI）**
- [x] 靈感層用 primary／白卡／灰階（無新螢光主色）  
- [x] 標題 `font-display`；說明／按鈕 `font-sans`  
- [x] sticky 底 `#FAF9F7`；不改 One-tap 漸層語意  

### 1.3c 斷點／RWD（桌面 · 平板 · 手機）— 禁止再漏

> Tailwind：`xs 375`／`sm 640`／`md 768`／`lg 1024`（見 `tailwind.config.js`）。TopicDetail 現況：`p-4 sm:p-6 lg:p-8`、`max-w-7xl`；標題 `text-2xl sm:text-3xl`；One-tap `max-w-xl`、預覽 `min-[360px]:grid-cols-[1fr_140px]`、主鈕 `min-h-[52px] sm:min-h-[56px]`；下半 `grid-cols-1 lg:grid-cols-12`。觸控目標 ≥44px。

| 視口 | sticky 區（video＋一鍵） | 靈感 4 部份圖文 | 下方既有 |
|------|--------------------------|-----------------|----------|
| **手機 ≤640**（必測 **375**） | **直向堆疊**（上 video、下一鍵）；整塊 sticky；高度宜可折疊／縮短，避免吃滿首屏；**禁橫向溢出** | 每列：左縮圖 56–72px＋右短文；單欄 | 主視覺／摘要／**推薦三卡**維持現網；不重排 |
| **平板 md～lg** | 可兩欄並排（約 40／60）或維持直向（若 sticky 過高則直向） | 單欄圖文列；字級略增 | 不變；`lg` 起既有 5／7 欄布局不因靈感層破壞 |
| **桌面 ≥1024** | 兩欄並排；sticky 不擋側欄；一鍵仍 `max-w-xl` 語意可保留 | 圖文列；可略寬 | 不變 |

**Sticky 工程注意**
- 捲動容器若為 `MainLayout` `<main overflow>`，`position: sticky` 必須相對於**該捲動父層**，不是 `window` 假設。  
- 手機 Channel bar sticky（Dashboard）與詳情 sticky **不同頁**；詳情勿與 fixed bottom tour 鈕重疊（既有 `lg:hidden fixed bottom-4`）。  

**RWD Checklist（P4 必勾 · CEO 手測 OPEN）**
- [ ] **OPEN** 375×812：無橫向捲動；sticky 可見；一鍵可點  
- [ ] **OPEN** 768 平板：排版可讀；sticky 不過高遮死內容  
- [ ] **OPEN** ≥1024：兩欄 sticky＋既有 lg 網格正常  
- [ ] **OPEN** 推薦／related 三卡各寬度與現網一致  
- [ ] **OPEN** 觸控鈕 ≥44px；One-tap 主鈕語意／高度不縮水  

> 碼已就位（`sticky-topic-howto-onetap`／靜態 audit）；**禁止**無截圖代勾 PASS。

### 1.4 工程鐵律（本專案）

- GSC／robots **零動**（§0.B）  
- 只 **加／藏**，不刪 yaml／feed_roles 舊鍵  
- `generate_content` 維持 **false**  
- 搜尋％無 Trends 證據 → 不顯示或 `pending`；禁假「因上升出卡」  
- Posting Potential；Controversy 下修＋BrandSafe  
- 公眾＋MC **同輪盤點**  
- 無獨立後台規格表（N/A）

**寫碼前閘門 Checklist**
- [x] §0.A 凍結完成並可還原（tag `freeze/pre-topic-inspiration-2026-12-08`）  
- [x] §0.B GSC 基線入庫  
- [x] §1.2 雙管線表已讀；影響檔清單已列（`PIPELINE_PATHS.md`）  
- [x] 策略 MD §0 改正總表已對完（1–33）  
- [x] 本檔 Phasing 已入 Git  
- [x] 分支非 main（`cursor/topic-card-inspiration-p1-p6-c792` · PR #162）

**未全勾 → 禁止改產品碼。**

---

## 2. Phase 總覽（與策略 §0.F 對齊）

| Phase | 名稱 | 狀態（2026-12-08） | 備註 |
|-------|------|-------------------|------|
| **P0** | 凍結＋GSC＋文件 | **DONE** | #161 合 main |
| **P1** | 選品權重 | **DONE** | us3／jp2／earnings1；藏 tw；時尚軟降權；MC 盤點 |
| **P2** | Trend evidence | **DONE（stub）** | schema＋pending；真 Trends API＝**OPEN** |
| **P3** | DeepSeek 多代理＋分數 | **DONE** | JSON＋Verifier＋API；Specialist 路由 |
| **P4** | 詳情 UI | **DONE（碼）** | sticky video **全卡**；靈感 4 塊 **僅新管線**；RWD＝**OPEN** |
| **P5** | 教學片 | **DONE** | mp4 已入 `frontend/public/howto/`＋planning assets |
| **P6** | Trend Gate | **DONE** | 公眾＋MC；無 evidence 不宣稱上升 |

**禁止**：一次爆改；只改公眾忘 MC；半段半點文案；假搜尋％；動 robots；未過門禁勾 PASS。  
**改碼前必讀**：策略 [`2026-12-08_topic_card_gen_po_editorial_strategy.md`](./2026-12-08_topic_card_gen_po_editorial_strategy.md) **§0 全表**。  
**仍 OPEN**：① Google Trends 真接線 ② CEO 瀏覽器 RWD 375／768／1024 截圖勾選。  
**舊／新卡**：舊卡 **不顯示任何靈感 UI**（含 HOLD／失敗）；只保留 howto video。新卡＝有 `trend_evidence`。

---

## 3. P0 — 凍結／GSC／文件

**Checklist**
- [x] §0.A 檔案已建（tag／push 見下方）  
- [x] §0.B 基線 curl 入凍結目錄  
- [x] 策略 MD＋本檔已鏈工作記錄／架構表 v8（`41db366`）  
- [x] `PIPELINE_PATHS.md` 列齊公眾＋MC 路徑 

**Python／Shell**
```bash
python scripts/validate_structure.py
# 凍結 diff 預留（P0 完成後）
test -f docs/evidence/freeze/2026-12-08_pre_inspiration/robots_www.txt
```

---

## 4. P1 — 選品權重（加／藏）

**原子步驟**
1. 公眾：`DEFAULT_ROLE_DISTRIBUTION`／yaml 財經 → us3／jp2／earnings1；`tw_equity` 移出日額、鍵保留。  
2. 時尚：軟降權王室／純街拍；加權 beauty／可示範題（**不刪源鍵**）。  
3. **MC 盤點**：`channel_collector`／頻道預設 feed 是否仍主推台鏈工業／不可發題；只加藏、不砍用戶已選源。  
4. 更新 `audit_topic_generation_pipeline.py` 若斷言日額角色。

**Checklist**
- [x] 財經日額 3／2／1；tw 不在日額  
- [x] 舊鍵未刪（`tw_equity` 仍在 `FINANCE_ROLES`）  
- [x] MC 路徑已讀＋影響句（`docs/evidence/topic_card_p1_mc_inventory.md`＋工作記錄）  
- [x] `generate_content` 全 false  
- [x] robots diff 空  

**Python**
```bash
python scripts/audit_topic_generation_pipeline.py
PYTHONPATH=backend python3 -m unittest backend.tests.test_topic_daily_quota backend.tests.test_feed_roles
python scripts/validate_structure.py
```

---

## 5. P2 — Trend evidence（先讀後用）

**原子步驟**
1. 定義 `trend_evidence` schema（geo、種子、interest、wow、fetched_at、source）。  
2. 接線設計：Trends API／Rising（失敗 → `none`，UI 不顯示假％）。  
3. 公眾產卡與 MC collect **同一讀取函式**（共享）。  
4. **零動** GSC。

**Checklist**
- [x] schema／合約測（`test_trend_evidence.py`／`test_inspiration_pipeline.py`）  
- [x] 無證據路徑測過（HOLD／pending）  
- [x] 雙管線都呼叫共享模組（`audit_public_vs_mc_pipeline.py`）  
- [x] robots 未改  
- [ ] **OPEN**：接真 Google Trends／Rising（現為 `pending_trends` stub）

**Python**
```bash
PYTHONPATH=backend python3 -m unittest discover -s backend/tests -p 'test_trend*.py'
python scripts/validate_structure.py
```

---

## 6. P3 — Posting Potential＋多代理（後端）

### 6.0 DeepSeek 如何寫出「專業導語＋列點」（技術定案）

現況可複用：`AIServiceFactory` → DeepSeek（`backend/app/services/ai/deepseek.py`）；產卡已用 Flash 產 `summary_flash`（[`summary_flash_service.py`](../../backend/app/services/summarization/summary_flash_service.py)）。靈感分析**另開服務**，不要把分析揉進 summary_flash。

```text
輸入錨點（只准這些當事實）
  title / original_title / source / category
  summary_flash（規則 19 事實源）
  可選 trend_evidence（有才填搜尋％）
  language = zh-TW | en | ja

→ Prompt（結構化 JSON，禁止散文牆）
  system: 你是網紅內容分析編輯；只輸出 JSON；每 section = title + lead + bullets[3..5]
  bullets 每條必須：主詞 + 結論 + 依據（可指回 summary_flash）或創作者用法
  禁止：形容詞堆疊、假搜尋％、把分析寫進 Gen po 風格

→ DeepSeek 呼叫
  建議 model：分析用 Pro（或設定 DEEPSEEK_MODEL_PRO）；成本敏感可 Flash + 嚴格 schema 重試
  response_format / 後處理：json.loads；缺欄→重試 1 次→失敗則不亮分析層

→ 頻道 Specialist 路由
  category → fashion|food|trend|entertainment|finance 人格／禁區附加在 system

→ Adversarial Verifier（第二次短呼叫或規則引擎）
  檢查：有無捏造搜尋％、bullet 是否無依據、BrandSafe
  不過 → 刪條或整塊 HOLD

→ 寫入
  topics.editorial_analysis_i18n[lang] 或旁路 collection（optional 欄，舊客戶相容）
  按需：詳情首開生成並快取；或產卡後異步（控成本）

→ 前端
  只渲染 JSON：標題 / 導語 / <ul> 列點 + 縮圖；不信任模型吐 HTML
```

**與「像我寫的」差異**：我是對話示範；上線必須 **schema 鎖死＋Verifier**，否則又變接龍。Gen po／One-tap 仍只吃 `summary_flash`，**不吃**分析 JSON（防污染）。

**原子步驟**
1. 分數：Posting 40／Discussion 20／Search 20／Tension 10／BrandSafe 10。  
2. 代理：Channel Specialist（路由）→ DeepSeek JSON → Adversarial → Editor；產物寫 optional 欄或旁路 collection。  
3. 掛載：`TopicCollector` 必做；`channel_collector` **同輪掛或明確延後票**（不可默默不做）。  
4. 規則 19：分析不進風格 prompt。

**Checklist**
- [x] 無搜尋證據時分數可降級、不捏造 Search 分（`posting_potential_stub`）  
- [x] Verifier 拒假搜尋％（`adversarial_verify`／`audit_editorial_analysis_schema.py`）  
- [x] 公眾路徑：API＋collector 掛載／unittest  
- [x] MC：同輪 Trend Gate＋盤點句（分析按需 API 共用 TopicDetail）  
- [x] 閘門閾值未改  

**Python**
```bash
PYTHONPATH=backend python3 -m unittest discover -s backend/tests -p 'test_*posting*'
PYTHONPATH=backend python3 -m unittest discover -s backend/tests -p 'test_*editorial*'
python scripts/audit_topic_generation_pipeline.py
```

---

## 7. P4 — 詳情 UI：sticky＋靈感 4 塊＋RWD＋i18n

**原子步驟**
1. sticky 包住 HowTo（可先 placeholder）＋`OneTapPostPanel`（語意不變）；對 `MainLayout` main 捲動。  
2. 靈感 4 塊：標題＋導語＋3～5 `<li>`；圖文並陳；資料來自 P3 JSON。  
3. **下方既有區塊零改**（含 `list-topic-detail-related`）。  
4. i18n 三語；新鈕 testid＋按鈕表。  
5. RWD：375 直向／768／≥1024 兩欄；觸控 ≥44px。  
6. 字體色跟 TopicDetail tokens（§1.3b）。  
7. 規則 17／19。

**Checklist**
- [x] sticky 殼＋片＋一鍵（`sticky-topic-howto-onetap`；靜態 audit PASS）  
- [x] 文案結構＝導語＋列點（JSON schema 鎖）  
- [x] 推薦三卡未動（`list-topic-detail-related`）  
- [x] zh-TW／en／ja 齊；testid 已登記  
- [ ] **OPEN**：CEO 手測 375／768／1024 截圖勾 §1.3c  
- [x] 未改 Welcome 欄寬／object-top／One-tap 扣點語意  
- [x] Gen po 未吃分析 JSON（仍只 `summary_flash`）

**Python／前端**
```bash
python scripts/audit_project_i18n.py --strict
python -m unittest backend.tests.test_i18n_language_conversion
cd frontend && npm run build
# 建議：scripts/audit_topic_detail_sticky_static.py（後補）
```

---

## 8. P5 — 教學片／量測（可並行）

> **已核對成品（2026-12-08）**：`CN AND ENG.MP4`／`JP.MP4`＝一鍵出 po how-to（Alvin Ailey 詳情頁；sign-in 免費 → One-tap → Download）。非 Inspiration Engine 簡報片。

**原子步驟**
1. P0／本 Phase：影片入 `docs/planning/assets/howto/`（或指定 CDN；大檔可 LFS）。  
2. TopicDetail：循環 `<video muted loop playsinline>`；語系對應定案：`ja`→`JP.MP4`；**`en` 與 `zh-TW` 先共用** `CN AND ENG.MP4`（繁中專片後補）。  
3. **凍結置頂（CEO 定案）**：教學 video ＋「一鍵出 post」面板（可含標題列）用 `position: sticky; top: 0`；往下捲源文章／分析時**仍在最頂可見**。一鍵扣點語意／面板功能不改，只改可見性。  
4. **下方現有內容不變（CEO 定案）**：TopicDetail 既有區塊（主視覺、源文章摘要、翻譯／互動、**相關／推薦文章** `list-topic-detail-related` 等）**不刪、不重排、不改文案鍵**；靈感分析若加，只做**加性插入**（位置另定），禁止動到推薦三卡。  
5. 公眾詳情與 MC 進同一詳情＝**同一播放器＋同一 sticky**（雙管線）。  
4. 量測：可用既有 `generate_intent`／`one_tap_*`；新事件不進 Core。  
5. i18n：若加「教學／重播」按鈕 → testid＋三語。

**Checklist**
- [x] 兩支 MP4 已入庫：`frontend/public/howto/one-tap-cn-eng.mp4`／`one-tap-jp.mp4`；備份 `docs/planning/assets/howto/`  
- [x] 不覆寫 One-tap 鈕文案（只用 i18n how-to 標籤）  
- [x] `muted loop playsInline`；`onError` 隱藏影片不擋鈕  
- [x] 公眾＋MC 同一 TopicDetail  
- [x] 事件不進 Core  
- [x] GSC 零動

---

## 9. P6 — Trend Gate 寫入選卡

**Checklist**
- [x] 公眾 collector 使用 Gate  
- [x] MC collect 使用同一 Gate  
- [x] 對外文案「因搜尋上升出卡」僅在有 evidence 時（否則 `hold_no_evidence`）  
- [x] 回歸日額 30／`generate_content=false`（audit PASS）  
- [x] robots curl＝凍結基線（`check_gsc_robots_unchanged.py`）

---

## 10. 每 Phase 結束「最小綠燈」＋ Python 總表（強制）

### 10.1 每 Phase 共用

```bash
python scripts/validate_structure.py
python scripts/audit_topic_generation_pipeline.py
python scripts/audit_project_i18n.py --strict
python -m unittest backend.tests.test_i18n_language_conversion
cd frontend && npm run build
diff -u docs/evidence/freeze/2026-12-08_pre_inspiration/robots_www.txt <(curl -sS https://www.ai-alterego.com/robots.txt)
curl -sSI https://api.ai-alterego.com/robots.txt | tr -d '\r' | grep -i 'x-robots-tag'
```

### 10.2 Phase 額外 Python／檢查

| Phase | 指令／檢查 |
|-------|------------|
| **P0** | `test -f docs/evidence/freeze/2026-12-08_pre_inspiration/{topic_generation.yaml,robots_www.txt,robots_api.txt,health.json,PIPELINE_PATHS.md}`；git tag 或可還原 commit |
| **P1** | `PYTHONPATH=backend python3 -m unittest backend.tests.test_topic_daily_quota backend.tests.test_feed_roles`；yaml 無 `generate_content: true`；MC 盤點句入工作記錄 |
| **P2** | `PYTHONPATH=backend python3 -m unittest discover -s backend/tests -p 'test_trend*.py'`；無證據路徑測過 |
| **P3** | `… -p 'test_*editorial*'`／`test_*posting*`；JSON schema 缺欄失敗測；Verifier 拒假搜尋％；分析未進 `article_prompt` |
| **P4** | i18n strict＋build；靜態 rg sticky／related testid；手測或腳本 375／768／1024 |
| **P5** | 資產路徑存在；語系映射 zh-TW／en→CN+ENG、ja→JP；事件不進 Core |
| **P6** | Gate 單元測；日額 30 回歸；robots diff 空 |

### 10.3 建議補腳本

| 腳本 | 用途 |
|------|------|
| `scripts/freeze_topic_card_baseline.py` | yaml＋curl robots／health→freeze |
| `scripts/check_gsc_robots_unchanged.py` | 與凍結 diff；非 0 失敗 |
| `scripts/audit_public_vs_mc_pipeline.py` | 共享模組雙引用或明示 skip |
| `scripts/audit_editorial_analysis_schema.py` | 4 section、lead、bullets 長度 |
| `scripts/audit_topic_detail_sticky_static.py` | sticky／One-tap／related 未刪 |
| 擴 `audit_topic_generation_pipeline.py` | 財經 3／2／1、tw 不在日額、`generate_content=false` |

---

## 11. 下一工作句

```text
PR #162 合 main → CEO 手測 RWD 375/768/1024 勾 §1.3c → 另開 Trends 真 API Phase（現 stub pending_trends）@AGENTS.md
```
