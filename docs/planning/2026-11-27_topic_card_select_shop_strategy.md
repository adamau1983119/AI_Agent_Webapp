# 主題卡 Select Shop 策略（市場＋卡規）

> **日期**：2026-11-27（星期五）起草 · **2026-12-01（星期二）定案補記**（HKT）  
> **性質**：市場策略／產卡選品（**本檔仍未改產品碼**；改碼另開）  
> **SoT 對照**：[`工作記錄.md`](../../工作記錄.md) · [`專案完整架構表_v8.md`](../../專案完整架構表_v8.md) · [`backend/config/topic_generation.yaml`](../../backend/config/topic_generation.yaml) · [`backend/app/config/feed_roles.py`](../../backend/app/config/feed_roles.py) · [`backend/app/models/channel.py`](../../backend/app/models/channel.py)  
> **狀態**：**五頻道 × 各 6＝每日 30** 已鎖；**五頻道卡規全部已鎖**（時尚美妝／健康飲食／AI 科技趨勢／亞洲娛樂／環球股市）。鐵律：加／藏不改結構、對 Google Search 零影響、廣告軟閘 fail-open、韓泰題材以英日中站為主。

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

### 0.3 廣告閘 vs 紅信

跳過不合格 entry → 換下一篇 → **仍湊滿每類 6**（fail-open）。禁止因閘導致 digest 紅信。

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

**方向對（內容＝選品）**；站內仍更支持「註冊→compose 斷點」。Select shop＝更嚴入選＋加／藏擴類；廣告閘不得犧牲日額 30。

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

**RSS：不足** — 缺專職美妝（Allure／ELLE Beauty）；缺泰英源（Bangkok Post Life）；韓題材主用 Soompi／Variety／SCMP 等，諺文站備援。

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

**RSS：半夠（MC 池）** — 公眾 `feed_roles` 尚無 finance；MC／`channel.py` 有 **Bloomberg**、**Yahoo Finance**、**Nikkei Asia**、Economist Finance。**缺口**：台灣股市專源（公開產卡需補，如經濟日報／MoneyDJ／CMoney 等英／繁中可用 feed）；須嚴閘券商推廣、開戶導流、付費喊單廣告；優先長文走勢／財報專題，降權純 ticker 流水快訊。

角色例：`us_equity_feature`×2、`jp_equity`×2、`tw_equity`×1、`earnings_feature`×1。

---

## 10. 刻意不做（本檔）

- 未改 `topic_generation.yaml`／`feed_roles`／前端／i18n／robots  
- 未改扣點、`generate_content`  
- 未做全站韓／泰顯示語  

---

## 11. 建議下一工作句

```text
五頻道卡規已齊（5×6＝30）；另開改碼：feed_roles／topic_generation.yaml 加性擴類＋收窄；digest 期望值跟 yaml；廣告軟閘 fail-open；GSC／robots 零動 @AGENTS.md
```

**並行**：補 Day14；記 GSC robots 驗證。請儘快 **merge PR #150** 以免 main 再看不到本檔。
