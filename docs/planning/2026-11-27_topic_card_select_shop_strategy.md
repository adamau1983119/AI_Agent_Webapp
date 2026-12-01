# 主題卡 Select Shop 策略（市場＋卡規）

> **日期**：2026-11-27（星期五）起草 · **2026-12-01（星期二）定案補記**（HKT）  
> **性質**：市場策略／產卡選品（**本檔仍未改產品碼**；改碼另開）  
> **SoT 對照**：[`工作記錄.md`](../../工作記錄.md) · [`專案完整架構表_v8.md`](../../專案完整架構表_v8.md) · [`backend/config/topic_generation.yaml`](../../backend/config/topic_generation.yaml) · [`backend/app/config/feed_roles.py`](../../backend/app/config/feed_roles.py) · [`backend/app/models/channel.py`](../../backend/app/models/channel.py)  
> **狀態**：**五頻道方向已定**；**時尚美妝卡規已鎖**；其餘四頻道卡規待續寫。鐵律：加／藏不改結構、對 Google Search 零影響、廣告軟閘 fail-open。

---

## 0. 2026-12-01 定案摘要（補回／防消失）

上週五（11-27）策略稿曾只在 PR 分支、**未合 `main`**，看起來像「消失」。本節為正式定案摘要，後續章節保留原分析。

### 0.1 工程鐵律（Adam）

1. **對 Google Search 無影響**：不改 `robots.txt`／sitemap／canonical／`useNoindex`／轉址；產卡是貨架增量。  
2. **只新增或隱藏**：不刪核心結構、不刪舊 i18n／舊 RSS 鍵；用隱藏＋加源。  
3. **減少融合風險**：digest／health **期望值跟 yaml 加總**（勿寫死 15）；廣告閘擋篇不擋額。

### 0.2 五頻道三語名

| 內部鍵 | 繁中 | English | 日本語 | 狀態 |
|--------|------|---------|--------|------|
| `fashion` | 時尚美妝 | Fashion & Beauty | ファッション＆ビューティー | 卡規已鎖 |
| `food` | 健康飲食 | Healthy Eating | 健康的な食 | 待卡規 |
| `trend` | 環球趨勢 | Global Trends | グローバルトレンド | 待卡規 |
| `entertainment`（新） | 亞洲娛樂 | Asian Entertainment | アジアエンタメ | 待卡規 |
| `finance`（新） | 環球股市 | Global Finance | グローバル金融 | 待卡規 |

`generate_content` 維持 **false**。每日總額＝各頻道卡規加總（時尚美妝＝**6**；其餘未鎖前勿寫死 25）。

### 0.3 廣告閘 vs 紅信

廣告／贊助必須落閘，但**必須保證每日按數量生成**。形狀＝跳過不合格 entry → 換下一篇 → **仍湊滿配額**（fail-open）。來源池加寬吸收損耗。禁止因閘導致 digest 紅信。

### 0.4 路線判決（相對 11-27 待決 1～4）

| 路線 | 判決 |
|------|------|
| 1 先精品三類 | **併入**（三類收窄＋改名） |
| 2 並行加兩類 | **採用（加性）**；額度按卡規，非盲目「各 5」 |
| 3 替換砍類 | **否決**（改隱藏） |
| 4 只加一類 | **被五頻道定案取代** |

---

## 1. 觀察與假設（使用者提出 · 11-27）

1. Welcome 改版後，客人願意多看主題卡，但少往下看其他卡。  
2. 一直以來甚少客人登入並使用 AI 生成文章／標題圖。  
3. 產品重點＝網紅助理；約 1 分鐘七步可出 IG／FB PO。  
4. 幾乎無人用過「我的頻道」。  
5. **大膽假設**：主題卡內容不夠吸引 → 不想生成文＋標題圖。  
6. 證據：自家 IG 多數 post 僅約 **3～10** 觀看；韓劇／亞洲娛樂相關可到約 **17**；比特幣／財經相關約 **20** → 演算法不推＝標題／內容弱。  
7. 內容才是網紅一切 → 應加強 RSS 主題卡搜尋／入選邏輯。  
8. 先釐清現有三類邏輯：有沒有按「最好／最新 SEO」才產卡？  
9. 定位應像 Joyce／連卡佛：**Select shop**——把最精品卡送到客人面前，有興趣才生成。  
10. 擬新增：**亞洲娛樂**（日／韓／泰明星娛樂）、**環球股市**（日／台／美股票）。  
11. 現有三類擬收窄題材：時尚／健康飲食／環球趨勢（見 §0.2 定名）。

---

## 2. 市場策略可行性結論（一句）

**方向對（內容＝選品，不是再堆 CTA）**；站內數據仍**更支持**「註冊→第一次 compose 斷點」與「MC 未進漏斗」，「卡不夠好看」尚未單獨證成。IG 可作選題信號。Select shop＝更嚴入選＋加／藏擴類；廣告閘不得犧牲日額。

---

## 3. 站內證據（已有）vs 假設缺口

| 判斷 | 狀態 | 依據摘要 |
|------|------|----------|
| Welcome 後落地偏 Dashboard | ✅ 支持 | 中檢：後窗 `/dashboard` 9；週 11-16～22 落地 dashboard 22 |
| 少生成／少 compose | ✅ 支持 | funnel breakpoint＝`signup_to_first_compose` |
| 「我的頻道」幾乎無人用 | ✅ 支持 | 護城河＝MC；獲客漏斗未量 MC |
| 主題卡「內容不吸引」＝主因 | ⚠️ 未證 | 缺開卡→生成率、Day14 |
| 自家 IG 觀看低 → 題材要對市場 | 🟡 假說可用 | 韓劇／比特幣相對高＝選題信號 |

**並行營運**：Welcome GA4 **Day14**（原定 2026-11-26）仍 ⏳；GSC robots 驗證已開始（PR #148），轉址／register noindex 預期失敗可忽略。

---

## 4. 現行產卡邏輯（問 8 答案）

**沒有**按「最好最新 SEO」產卡。

| 機制 | 現況 |
|------|------|
| 三類 ID | `fashion`／`food`／`trend` |
| 配額 | 每日 04:00 HKT × 各 **5**＝**15**；`generate_content: false` |
| 選源 | [`feed_roles.py`](../../backend/app/config/feed_roles.py) 每類 5 角色 × 1；RSS **源站順序** |
| 關卡 | 正文長度、付費牆、圖可壓 JPG |
| SEO／精品重排 | **無**（`selection.mode: off`） |

→ 現狀＝「可信 RSS 里最新且過關的一篇」，**不是** Select shop 精品櫃。

---

## 5. 頻道卡規 1：時尚美妝（`fashion`）— **已鎖 · 2026-12-01**

### 5.1 產品定義

| 項 | 鎖定 |
|----|------|
| 地區 | **歐美／韓國／日本／泰國** |
| 配額 | **3 張時尚 + 3 張美妝＝6**／日 |
| 內容優先 | **專題／可討論趨勢**（例：2027 美妝走勢）＞快訊／單品開箱 |
| 廣告 | 軟閘跳過贊助／affiliate／shop；fail-open 仍湊滿 6 |
| 結構 | 單一 `Category.fashion`；`role_distribution`＝時尚×3＋美妝×3（不另開 DB 類） |

### 5.2 RSS 足夠性（系統搜尋結論：**不足**）

| 需求 | 系統現有 | 足夠？ | 必補（實作前 validator） |
|------|----------|--------|--------------------------|
| 歐美時尚 | Vogue／Elle／BoF／WWW／Guardian Fashion 等 | 夠 | 街潮 Hypebeast 等改**隱藏**為次選 |
| 歐美美妝 | 公開池**無** Allure／ELLE Beauty | **不足** | Allure `https://www.allure.com/feed/rss`；ELLE Beauty `https://www.elle.com/rss/beauty.xml/` |
| 韓國 | MC：W Korea、Vogue Korea；公開未掛 | 時尚可借；美妝弱 | 加入公開 `fashion_kr`／`beauty_kr` |
| 日本 | MC：WWD Japan；公開偏薄 | 偏薄 | 借 WWD Japan；備援全球 Vogue |
| 泰國 | **全庫無** | **不足** | Bangkok Post Life `https://www.bangkokpost.com/rss/data/life.xml`；L'Officiel Thailand `https://www.lofficielthailand.com/feed`（Vogue TH 無公開 RSS → 不硬接） |
| 專題優先 | 無標題錨 | 弱 | trend／forecast／outlook／走勢／特集 加分 |
| 廣告 | 僅付費牆 | **不足** | sponsor／affiliate／shop 軟閘 |
| `BEAUTY` enum | 有類別名、**無 RSS 池** | — | 不另開公眾 DB 類；用 fashion 下 beauty 角色 |

### 5.3 建議公開角色（加／藏）

- 時尚×3：`fashion_euus`（Vogue／Elle／BoF）、`fashion_kr`（Vogue Korea／W Korea）、`fashion_jpth`（WWD Japan＋泰源）  
- 美妝×3：`beauty_euus`（Allure／ELLE Beauty）、`beauty_kr`、`beauty_asia`（美人圈次選＋泰備援；廣告嚴閘）  
- yaml：`fashion.count: 6`，上列各 1。

---

## 6. 其餘四頻道（待卡規）

請用與 §5 相同格式定義後再盤點 RSS：

| 頻道 | 公開現況摘要 |
|------|----------------|
| 健康飲食 `food` | healthy 僅 Eat This Not That；缺中年健康源 |
| 環球趨勢 `trend` | TC／Verge／WIRED 偏雜訊；缺 AI／政治專題錨 |
| 亞洲娛樂 | 公眾無；MC 有 Soompi／Natalie／Variety… |
| 環球股市 | 公眾無；MC 有 Bloomberg／Nikkei／Yahoo Finance… |

---

## 7. 刻意不做（本檔）

- 未改 `topic_generation.yaml`／`feed_roles`／前端類別／i18n  
- 未改扣點、`generate_content`、按鈕  
- 未改 robots／sitemap（GSC 零影響）  

---

## 8. 建議下一工作句

```text
續定義健康飲食卡規（地區／配額／優先／廣告），對照 feed_roles 盤點 RSS；時尚美妝已鎖勿重開 @AGENTS.md
```

**並行**：補 Day14 證據；等／記 GSC robots 驗證結果。
