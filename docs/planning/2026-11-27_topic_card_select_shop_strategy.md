# 主題卡 Select Shop 策略（市場＋卡規）

> **日期**：2026-11-27（星期五）起草 · **2026-12-01（星期二）定案補記**（HKT）  
> **性質**：市場策略／產卡選品（**本檔仍未改產品碼**；改碼另開）  
> **SoT 對照**：[`工作記錄.md`](../../工作記錄.md) · [`專案完整架構表_v8.md`](../../專案完整架構表_v8.md) · [`backend/config/topic_generation.yaml`](../../backend/config/topic_generation.yaml) · [`backend/app/config/feed_roles.py`](../../backend/app/config/feed_roles.py) · [`backend/app/models/channel.py`](../../backend/app/models/channel.py)  
> **狀態**：**五頻道 × 各 6＝每日 30** 已鎖；**五頻道卡規全部已鎖**（時尚美妝／健康飲食／AI 科技趨勢／亞洲娛樂／環球股市）。鐵律：加／藏不改結構、對 Google Search 零影響、**選品偏好軟、日額硬**（fail-open 防紅信）、韓泰題材以英日中站為主；Welcome 改碼時鎖欄寬＋大卡 `object-top`；§14 原子化分階段＋Python 門禁。

---

## 0. 2026-12-01 定案摘要

上週五（11-27）策略稿曾只在 PR 分支、**未合 `main`**，看起來像「消失」。本節為正式定案；後續章節保留原分析與卡規細節。

### 0.1 工程鐵律（Adam）

1. **對 Google Search 無影響**：不改 `robots.txt`／sitemap／canonical／`useNoindex`／轉址。  
2. **只新增或隱藏**：不刪核心結構、不刪舊 i18n／舊 RSS 鍵。  
3. **減少融合風險**：digest／health **期望值跟 yaml 加總**（**勿寫死 15**）；廣告閘擋篇不擋額。

### 0.2 五頻道三語名＋日額

| 內部鍵 | 繁中 | English | 日本語 | 日額 | 卡規 |
|--------|------|---------|--------|------|------|
| `fashion` | 時尚美妝 | Fashion & Beauty | ファッション＆ビューティー | **6** | 已鎖 |
| `food` | 健康飲食 | Healthy Eating | 健康的な食 | **6** | 已鎖 |
| `trend` | **AI 科技趨勢**（原環球趨勢） | AI Tech Trends | AIテクノロジートレンド | **6** | 已鎖 |
| `entertainment`（新） | 亞洲娛樂 | Asian Entertainment | アジアエンタメ | **6** | 已鎖 |
| `finance`（新） | 環球股市 | Global Finance | グローバル金融 | **6** | 已鎖 |

`generate_content` 維持 **false**。**每日合計＝30**。

### 0.3 廣告閘 vs 紅信（＋供應現實）

**現場**：現行約 **10 天有 9 天湊不滿 15 張** → 供應已緊。任何「精品門檻」若做成硬擋，紅信會更頻。

規則：

1. 跳過明顯不合格 entry（硬廣告／垃圾）→ 換下一篇 → **仍盡量湊滿每類額度**（fail-open）。  
2. **禁止**因「不夠專題／不夠完美」而空手或短額觸發 digest **紅信**。  
3. 池子真的不夠時：**有多少出多少**；digest 用 yaml 期望值比對時，短額應標 **供應不足（黃／資訊）**，勿當系統故障紅警（改碼時實作）。  
4. 選品強化＝**加分／降權／排序**，不是新硬關卡。等到連續多日能穩定湊滿額，再考慮微調嚴度。

### 0.4 韓／泰題材與語言

- 韓／泰題材**盡量以英文／日文／中文網站**報導為主；諺文／泰文主站不當主池。  
- 產品顯示語仍只有 **zh-TW／en／ja**；**不做**全站加韓／泰 UI（另案、大工程）。  
- 例題「GAT 6」＝**GTA 6／Grand Theft Auto VI（俠盜獵車手 VI）**（遊戲支柱），非 GPT。

### 0.5 路線判決（相對 11-27 待決 1～4）

| 路線 | 判決 |
|------|------|
| 1 先精品三類 | **併入**（三類收窄＋改名） |
| 2 並行加兩類 | **採用（加性）**；日額 **5×6＝30** |
| 3 替換砍類 | **否決**（改隱藏） |
| 4 只加一類 | **被五頻道定案取代** |

### 0.6 選品補強＝軟偏好（Adam 同意＋防紅信約束）

以下「必須但曾忽略」項全部採 **軟偏好**：有則加分優先；無則照收合格稿。**不得**因缺鉤子／缺比例／缺日曆而拒稿或短額。

| 頻道 | 軟偏好 1 | 軟偏好 2 | 軟偏好 3 |
|------|----------|----------|----------|
| 時尚美妝 | 可示範動作／色號等 PO 鉤子 → 加分 | 品牌名可；導購連結／折扣碼 → 降權（明顯硬廣才跳過換篇） | 檔期關鍵字（FW／聖誕彩妝等）→ 加分；無檔期不拒 |
| 健康飲食 | 避開極端醫療宣稱／減肥藥硬廣 → 僅此可跳過換篇 | 「一餐可複製」結構 → 加分 | 帶本地飲食一句 → 加分 |
| AI 科技趨勢 | 理想配比 AI／幣／遊戲 → **有則盡量**；某柱當日 0 篇不紅 | 標題／摘要可人話一句 → 加分 | 大作／文化討論 → 加分；抽卡內購文 → 降權 |
| 亞洲娛樂 | 理想偏劇集專題＞花邊 → 排序；無劇則收明星熱聞 | 可討論且少劇透 → 加分 | 日本位＝韓流在日優先；純日娛可收但不搶韓主軸 |
| 環球股市 | 「非投資建議」敘事 → **生成文／UI 層**處理，不擋產卡 | 美／日／台盡量都有 → 能湊則湊；單區不足不紅 | 走勢／財報要素齊 → 加分；只有快訊也可收 |

**總則**：**日額達成 > 精品完美**。先養滿池（加／藏 RSS、加類），再慢慢把軟偏好權重調高。

---

## 1. 觀察與假設（使用者提出 · 11-27）

1. Welcome 改版後，客人願意多看主題卡，但少往下看其他卡。  
2. 一直以來甚少客人登入並使用 AI 生成文章／標題圖。  
3. 產品重點＝網紅助理；約 1 分鐘七步可出 IG／FB PO。  
4. 幾乎無人用過「我的頻道」。  
5. **大膽假設**：主題卡內容不夠吸引 → 不想生成文＋標題圖。  
6. 證據：自家 IG 多數 post 僅約 **3～10** 觀看；韓劇／亞洲娛樂相關可到約 **17**；比特幣／財經相關約 **20**。  
7. 內容才是網紅一切 → 應加強 RSS 主題卡搜尋／入選邏輯。  
8. 現行產卡**沒有**按「最好最新 SEO」重排（見 §4）。  
9. 定位：**Select shop**。  
10. 新增亞洲娛樂、環球股市；既有三類收窄／改名（見 §0.2）。

---

## 2. 市場策略可行性結論（一句）

**方向對（內容＝選品）**；站內仍更支持「註冊→compose 斷點」。Select shop＝加／藏擴類＋**軟排序**精品；**不得**用高門檻硬擋犧牲日額（現況常湊不滿 15，更不可再加硬關）。

---

## 3. 站內證據 vs 假設缺口

| 判斷 | 狀態 |
|------|------|
| Welcome 後落地偏 Dashboard | ✅ |
| 少 compose；MC 幾乎無人用 | ✅ |
| 「內容不吸引」＝主因 | ⚠️ 未證（缺 Day14／開卡→生成） |
| IG 選題信號 | 🟡 可用、樣本小 |

**並行**：Day14 仍 ⏳；GSC robots 驗證已開始（PR #148）。

---

## 4. 現行產卡邏輯（改碼前）

每日 04:00 HKT × 三類各 **5**＝**15**；`generate_content: false`；RSS 角色＋品質三關；`selection.mode: off`；**非 SEO 精品重排**。

→ 定案後目標改為五類各 **6**＝**30**（未改碼前正式域仍為 15）。

---

## 5. 頻道卡規 1：時尚美妝（`fashion`）— 已鎖

| 項 | 鎖定 |
|----|------|
| 地區 | 歐美／韓國／日本／泰國（韓泰用英日中站為主） |
| 配額 | **3 時尚 + 3 美妝＝6** |
| 優先 | 專題／可討論趨勢（例：2027 美妝走勢） |
| 廣告 | 軟閘；fail-open 湊滿 6 |

**RSS：已補（2026-12-01 · PR #151 增量）** — 公開 `feed_roles` active＝`fashion_euus`／`fashion_kr`／`fashion_jpth`／`beauty_euus`／`beauty_kr`／`beauty_asia` 各 1；專源含 Allure／Glossy／BEAUTY美人圈；泰英用 **Coconuts Bangkok**（Bangkok Post RSS 本環境 451，鍵／備援策略保留）。舊六角鍵加／藏不刪。韓題材主用 Soompi／Variety／SCMP 等，諺文站備援。

角色例：`fashion_euus`／`fashion_kr`／`fashion_jpth`／`beauty_euus`／`beauty_kr`／`beauty_asia` 各 1。

---

## 6. 頻道卡規 2：健康飲食（`food`）— 已鎖

| 項 | 鎖定 |
|----|------|
| 地區 | 歐美／韓國／日本／**台灣** |
| 配額 | **6**（中年健康美食／主題） |
| 優先 | 專題（例：如何保持 50 歲體態） |
| 廣告 | 軟閘；fail-open 湊滿 6 |

**RSS：不足** — 公開 healthy 僅 ETNT；必補 Harvard Health、EatingWell、MedlinePlus Older Adults；台灣借上下游；日文ライフハッカー嚴閘次選；隱藏 Eater／Mashed 餐廳向主角色。

角色例：`health_euus`×2、`health_feature`、`health_tw`、`health_asia`、`health_midlife`。

---

## 7. 頻道卡規 3：AI 科技趨勢（`trend`）— 已鎖

| 項 | 鎖定 |
|----|------|
| 顯示名 | **AI 科技趨勢**（鍵仍 `trend`） |
| 地區 | 歐美／韓國／日本／台灣 |
| 配額 | **6** |
| 支柱 | AI 科技／比特幣／最新遊戲（例：**GTA 6**） |
| 優先 | 專題可討論＞開箱／空投廣告 |
| 廣告 | 軟閘；fail-open 湊滿 6 |

**RSS：半夠** — 有 TC／WIRED／MIT TR 但雜；**必補** MIT TR AI feed、CoinDesk；遊戲借 Polygon／GamesIndustry.biz；台：科技新報／iThome；隱藏 Vox／Fast Company。

角色例：`ai_feature`×2、`crypto`×2、`games_news`×1、`asia_tech`×1。

---

## 8. 頻道卡規 4：亞洲娛樂（`entertainment`）— 已鎖

| 項 | 鎖定 |
|----|------|
| 聚焦 | **韓國娛樂為主**（劇集／明星熱門新聞） |
| 地區 | **韓國或日本**（韓題材以英／日／中站為主；諺文站備援） |
| 配額 | **6** |
| 優先 | **專題文章及可討論內容**（例：最新熱門韓劇；**2027 年焦點韓劇**） |
| 廣告 | 軟閘；fail-open 湊滿 6 |

**RSS：半夠（MC 池）** — 公眾 `feed_roles` 尚無 entertainment；MC／`channel.py` 已有 **Soompi**、**Variety**、**Natalie**、SCMP Entertainment（英日優先，符合韓泰來源鐵律）。改碼時須：**公開產卡**拉入韓娛樂專源、嚴閘雜訊（全球八卦／體育誤入）、專題／劇集焦點權重高於流水明星花邊。

角色例：`kdrama_feature`×2、`kstar_news`×2、`jp_k_wave`×1、`asia_ent_feature`×1。

---

## 9. 頻道卡規 5：環球股市（`finance`）— 已鎖

| 項 | 鎖定 |
|----|------|
| 地區 | **美國／日本／台灣** |
| 聚焦 | **股票現況**（行情／走勢／報表解讀） |
| 配額 | **6** |
| 優先 | **專題文章及可討論趨勢**（例：專題分析某一股票整段走勢、財務報表） |
| 廣告 | **必須留意是否廣告內容**；軟閘擋篇；fail-open 仍湊滿 6（保日額、防紅信） |

**RSS：半夠（MC 池）** — 公眾 `feed_roles` 尚無 finance；MC／`channel.py` 美／日／台可用：**Bloomberg**、**WSJ**、**Yahoo Finance**、**Nikkei Asia**、台 **經濟日報**。改碼時公開產卡須拉入上述區；**嚴閘**券商推廣／開戶導流／付費喊單廣告；優先長文走勢／財報專題，降權純 ticker 流水快訊。

角色例：`us_equity_feature`×2、`jp_equity`×2、`tw_equity`×1、`earnings_feature`×1。

---

## 10. Welcome 頁改碼鐵律（禁止回退 · 常漏）

現行（已合 main：**PR #144**／**#146**）：

| 項 | 鎖定 | 檔案 |
|----|------|------|
| 欄寬 | 主題區＋禮遇卡 **`max-w-md md:max-w-4xl`**（手機窄；平板／桌面加寬；**禁止**改回 `max-w-[1120px]`） | `frontend/src/pages/Welcome.tsx` |
| 大卡人臉 | lead 圖 **`object-cover object-top`**＋`h-48 sm:h-56 md:h-64`（避免只見風景、不見人臉） | `frontend/src/components/topics/MobileTopicList.tsx` |

五頻道上線時 Welcome **只許**：

1. `WELCOME_CATEGORIES` 擴成五鍵；每類仍 **1 大＋2 小**（limit≈3）。  
2. 三語更新 `welcomeSample.themesIntro`／區塊標題／`dashboard.categoryList` 等（禁硬編碼）。  
3. 某類 0 張 → empty，不整頁掛、不加硬篩。  

**不做**：不改 Hero／墨斑／禮遇卡結構／點數架；不碰 robots／SEO。

---

## 11. 待改正總表（防漏 · 勾選用）

### 11.1 文件／PR
- [x] 五頻道卡規＋軟偏好 §0.3／§0.6（本檔）  
- [x] Welcome 欄寬＋`object-top` 鐵律（§10）  
- [ ] **merge PR #150 → main**（否則 main 再「消失」）  

### 11.2 產卡改碼（另開分支；尚未做）
- [ ] `topic_generation.yaml`／`feed_roles`：五類各 **6**＝30；收窄舊三角  
- [ ] 公開產卡拉入 entertainment／finance RSS（加性；不刪舊鍵）  
- [ ] 補 RSS 缺口（美妝／泰／健康／AI／Coin／遊戲等）  
- [ ] 軟偏好排序；硬擋僅明顯廣告＋fail-open  
- [ ] digest／health：期望值＝yaml；短額＝供應黃訊勿紅信  
- [ ] API／Category／前端若寫死三類 → 放寬  
- [ ] i18n 顯示名對齊（含 `trend`→AI 科技趨勢）  
- [ ] 門禁：`audit_project_i18n --strict`、i18n unittest、`npm run build`  

### 11.3 Welcome 前端（產卡後或同輪）
- [ ] 五類區塊＋三語導語  
- [ ] **回歸**：欄寬未回退；大卡人臉頂對齊（375／平板／桌面）  

### 11.4 營運並行
- [ ] Welcome GA4 **Day14** 證據＋工作記錄結論  
- [ ] GSC robots 驗證結果入帳  

---

## 12. 刻意不做（本檔當下）

- 未改 `topic_generation.yaml`／`feed_roles`／前端／i18n／robots  
- 未改扣點、`generate_content`  
- 未做全站韓／泰顯示語  

---

## 13. 建議下一工作句

```text
merge PR #150；依 docs/planning/2026-12-01_select_shop_phasing_checklist_python.md P0→P4；每 Phase Python 門禁；Welcome 鎖欄寬＋object-top @AGENTS.md
```

**並行**：補 Day14；記 GSC robots 驗證。請儘快 **merge PR #150** 以免 main 再看不到本檔。

---

## 14. 原子化分階段計畫（Phasing）＋ Checklist ＋ Python 門禁

> **執行 SoT（完整 Checklist／Python）**：[`2026-12-01_select_shop_phasing_checklist_python.md`](./2026-12-01_select_shop_phasing_checklist_python.md)  
> 本節保留摘要；改碼勾選以該檔為準。

### 14.pre 寫碼前閘門（2026-12-01 二 · 重檢完成 · 尚未改產品碼）

#### README／必讀對齊結果

| 項 | 狀態 |
|----|------|
| 開發人員必讀規則 0／0.5／5／17／19 | ✅ 已讀 |
| README 規則 1～16、啟動檢查、禁 Mock／硬編碼 | ✅ 已讀 |
| Git：非 main；feature＋PR | ✅ `cursor/docs-md-audit-2026-11-27-55c0` |
| 工作記錄為日期 SoT；今日 **星期二** | ✅ |
| 架構表 v8／策略本檔／按鈕測試 ID（Welcome） | ✅ |
| 品牌：Welcome 維持既有字體／色；不改 Hero 結構 | ✅ |
| 規則 17 Python：`audit_project_i18n --strict`＋i18n unittest＋`npm run build` | ✅ 列入各 Phase |
| 規則 19：`generate_content: false`；`audit_topic_generation_pipeline` | ✅ 列入 P1 |

**結論**：文件閘門 ✅；**產品碼仍未改**（正確）。開 P1 前必須另開改碼分支，並按下方兼容表逐檔動。

#### 系統兼容性盤點（三類→五類 blast radius）

| 層 | 現況（兼容風險） | 改碼約束 |
|----|------------------|----------|
| **模型** | `topic.Category` **僅** fashion／food／trend；`channel.ChannelCategory` 已有 finance／entertainment | 擴 `topic.Category` 必須加性；舊卡仍可讀 |
| **yaml** | 三類各 **count:5**（日額 15）；皆 `generate_content: false` | 改五類各 **6**；**禁止** `true` |
| **日額計算** | `topic_day_hkt._CATEGORIES` 寫死三元組；`expected_topics_today()` 跟 yaml 加總 | 擴五元；digest 後備 `expected=15` 須改跟函式 |
| **公開 feed** | `rss_fetcher._CATEGORIES`、repo counts 三類 | 同步五類；舊 RSS 鍵只藏不加刪 |
| **前端型別** | `types`／`topics` API／Dashboard／Topics／Preferences／Tour／Trainer 多處 `'fashion'\|'food'\|'trend'` | P3 放寬；Preferences 權重若仍三滑桿＝另決策（本輪可暫留三主類權重＋新類預設） |
| **文字／i18n** | Welcome／dashboard 仍「時尚趨勢／美食與餐飲／社交趨勢」；`channels.category.*` 短名未對齊定案五名 | **只改 t() 鍵值**；zh-TW／en／ja 齊；禁硬編碼 |
| **按鈕** | Welcome 沿用 `list-welcome-topics`／`link-mobile-topic`／landing CTA | **不新增**按鈕則不動架構表；新鈕必雙表同步 |
| **版面** | `max-w-md md:max-w-4xl`；lead `object-top` | **禁止回退**；五區塊仍 1大+2小 |
| **Audit 腳本** | `audit_topic_generation_pipeline` 只印三類 | P1 必須擴斷言五類／30／false |

#### 文字統一性（定案顯示名 · 改 i18n 時對齊）

| 鍵 | 繁中 | EN | JA |
|----|------|----|----|
| fashion | 時尚美妝 | Fashion & Beauty | ファッション＆ビューティー |
| food | 健康飲食 | Healthy Eating | 健康的な食 |
| trend | AI 科技趨勢 | AI Tech Trends | AIテクノロジートレンド |
| entertainment | 亞洲娛樂 | Asian Entertainment | アジアエンタメ |
| finance | 環球股市 | Global Finance | グローバル金融 |

觸及：`welcomeSample.themesIntro`、`dashboard.categoryList`、`dashboard.fashionTrends`／`foodDining`／`socialTrends`（或新鍵）、`channels.category.*`。

---
### 14.0 Phase 總覽

| Phase | 名稱 | 產出 | 進入下一 Phase 條件 |
|-------|------|------|---------------------|
| **P0** | 文件入 main＋寫碼前閘門 | merge #150；§14.pre 兼容表已勾 | main 可見本檔；改碼另開分支 |
| **P1** | 設定擴類（yaml／roles） | 五類×6 設定；digest 期望跟 yaml | 靜態審計＋單元測試 PASS |
| **P2** | 閘與短額語意 | 軟偏好／廣告 fail-open；短額非紅 | 單元測試＋靜態檢查 PASS |
| **P3** | API／模型／i18n | 五類可篩、顯示名對齊 | i18n 三門禁 PASS |
| **P4** | Welcome UI | 五區塊＋導語；視覺回歸 | guest-entry 靜態＋手測 PASS |
| **P5** | 營運收口（可並行） | Day14＋GSC 入帳 | 工作記錄有證據句 |

**禁止**：P1～P4 一次大爆改；每 Phase 單獨 commit；未過門禁不進下一 Phase。

---

### 14.1 P0 — 文件入 main

**原子步驟**
1. 確認本檔 §0～§14 齊。  
2. merge **PR #150** → `main`。  
3. 工作記錄註「#150 已合」。

**Checklist**
- [ ] PR #150 merge  
- [ ] `main` 可讀本 planning 檔  

**Python／指令**
```bash
git fetch origin main && git show origin/main:docs/planning/2026-11-27_topic_card_select_shop_strategy.md | head -n 20
```

---

### 14.2 P1 — yaml／feed_roles 擴五類（加性）

**原子步驟**
1. `topic_generation.yaml`：五類各 target **6**；`generate_content: false` 全類。  
2. `feed_roles.py`：加 entertainment／finance；收窄舊三角關鍵字（隱藏勿刪鍵）。  
3. 補 RSS（美妝／泰／健康／AI／Coin／遊戲／韓娛／台股）— **只加**。  
4. 凡硬編碼「15」或「三類」期望值改讀 yaml 加總（含 `digest_topics.py` 後備）。

**Checklist**
- [ ] yaml 五類 ×6；無 `generate_content: true`  
- [ ] feed_roles 五類角色在；舊鍵未刪  
- [ ] `expected_topics_today()`（或同等）＝ yaml 加總 ≠ 寫死 15  
- [ ] 單元：`test_topic_daily_quota`／`test_feed_roles` 對齊 30  

**Python 門禁**
```bash
python scripts/audit_topic_generation_pipeline.py
python -m unittest backend.tests.test_topic_daily_quota backend.tests.test_feed_roles
# 改碼後應擴 audit：五類皆 generate_content=false（現腳本只印 fashion/food/trend，P1 須同步改腳本）
```

---

### 14.3 P2 — 軟偏好＋廣告閘＋紅信語意

**原子步驟**
1. 廣告／垃圾：跳過換篇（fail-open）。  
2. §0.6 軟偏好＝排序加分／降權，**不拒稿短額**。  
3. digest：短額 → 黃／資訊；僅系統故障才紅（對照 `check_obs_traffic_light`／digest 組裝）。  

**Checklist**
- [ ] publish_gate／選品無「精品硬擋導致短額紅信」路徑  
- [ ] 單元：`test_topic_publish_gate`、`test_topic_card_select` 仍 PASS  
- [ ] 文件／註解寫明短額≠紅  

**Python 門禁**
```bash
python -m unittest backend.tests.test_topic_publish_gate backend.tests.test_topic_card_select backend.tests.test_topic_post_scan
python scripts/check_obs_traffic_light.py
python scripts/check_observability_static.py
```

---

### 14.4 P3 — API／Category／前端契約＋i18n

**原子步驟**
1. 後端 Category／topics query 放寬 entertainment／finance。  
2. 三語：頻道正式名（含 AI 科技趨勢、亞洲娛樂、環球股市、健康飲食、時尚美妝）。  
3. `dashboard.categoryList`／相關鍵同步；禁硬編碼。  

**Checklist**
- [ ] API 可篩五類  
- [ ] i18n 三字典鍵對齊  
- [ ] 無裸 key  

**Python／前端門禁**
```bash
python scripts/audit_project_i18n.py --strict
python -m unittest backend.tests.test_i18n_language_conversion
cd frontend && npm run build
```

---

### 14.5 P4 — Welcome 五類 UI（視覺鐵律）

**原子步驟**
1. `WELCOME_CATEGORIES` → 五鍵；每類 limit≈3（1 大＋2 小）。  
2. 導語／標題三語。  
3. **禁止**改：`max-w-md md:max-w-4xl`；lead `object-top`。  
4. 擴 `check_v8_guest_entry_static.py`：斷言 Welcome 含 `md:max-w-4xl`、MobileTopicList 含 `object-top`、五類常數。  

**Checklist**
- [ ] 五區塊＋empty OK  
- [ ] 欄寬未回退  
- [ ] 大卡人臉頂對齊（375／平板／桌面手測）  
- [ ] guest-entry 靜態 PASS  

**Python／指令**
```bash
python scripts/check_v8_guest_entry_static.py
python scripts/check_landing_bf_ui.py
# 靜態抽樣（應 exit 0）
rg -n "max-w-md md:max-w-4xl" frontend/src/pages/Welcome.tsx
rg -n "object-top" frontend/src/components/topics/MobileTopicList.tsx
rg -n "WELCOME_CATEGORIES" frontend/src/components/topics/MobileTopicList.tsx
cd frontend && npm run build
```

---

### 14.6 P5 — 營運並行（可與 P1～P4 重疊）

**Checklist**
- [ ] Day14 GA4 證據檔＋工作記錄結論  
- [ ] GSC robots 驗證結果入帳  
- [ ] 正式域 `curl` robots 仍 `Allow: /`（**只驗證、不改碼**）

**指令（唯讀）**
```bash
curl -sS https://api.ai-alterego.com/robots.txt | head
curl -sSI https://api.ai-alterego.com/robots.txt | tr -d '\r' | grep -i robots
```

---

### 14.7 每 Phase 結束「最小綠燈」套餐

```bash
# 文件／結構
python scripts/validate_structure.py

# 產卡防線（規則 19）
python scripts/audit_topic_generation_pipeline.py

# 多語言鐵律（規則 17）— 凡動前端可見字或搜尋必跑
python scripts/audit_project_i18n.py --strict
python -m unittest backend.tests.test_i18n_language_conversion

# 前端
cd frontend && npm run build
```

**P1 額外**：`unittest` daily_quota＋feed_roles  
**P2 額外**：publish_gate＋card_select＋obs 靜態  
**P4 額外**：`check_v8_guest_entry_static.py`＋Welcome／object-top `rg`  

### 14.8 建議新建（P1／P4 改碼時補腳本，非本文件 PR）

| 腳本 | 用途 |
|------|------|
| 擴 `audit_topic_generation_pipeline.py` | 斷言五類存在、各 target=6、皆 `generate_content: false`、期望總和=30 |
| 擴 `check_v8_guest_entry_static.py` | 斷言五 `WELCOME_CATEGORIES`、`object-top`、`md:max-w-4xl` |
| （可選）`scripts/check_select_shop_static.py` | 一鍵跑 P1～P4 靜態斷言，防回歸寫死 15／三類 |
