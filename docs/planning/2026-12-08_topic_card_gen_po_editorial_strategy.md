# Topic Card／Gen po／編輯分析策略（2026-12-08）

> **狀態**：策略文件（本輪只落文件；未改產品碼／i18n／按鈕／產卡 yaml）  
> **分支**：`cursor/ga4-sa-reconnect-c792`（PR #160）  
> **關聯**：週報 [`docs/evidence/marketing/2026-11-30_week_report.md`](../evidence/marketing/2026-11-30_week_report.md) · Select shop [`2026-11-27_topic_card_select_shop_strategy.md`](./2026-11-27_topic_card_select_shop_strategy.md) · Board Review（Gemini 2026-12-06，見 §3）  
> **後台規格表**：無獨立檔（**N/A**）；產卡 SoT＝架構表 v8 Select shop 節＋`topic_generation.yaml`＋`feed_roles.py`

---

## 0. 先前討論「需要改正」總表（防漏清單）

> 本節＝對話以來所有已拍板／需改正項的**單一 SorT**。之後改碼或寫文件，**必須先對完本表**，禁止只做最新一句。

### 0.1 口徑與數據（必改認知）

1. **外部 compose＝0 ≠ compose 流程壞掉**  
   - Mongo：`ae_compose=7` 全是 staff（`adamau1983119@gmail.com`）；**external=0**。  
   - GA4 `generate_post=7` 同屬內部測試，**不可**當客戶採用。  
   - **真問題**：為何外部訪客**不想**產生貼文（inspiration），不是登入／註冊／點數／compose bug。

2. **逛卡已成立、專門度不足**  
   - 落地 `/dashboard` 高；Tier A open_users↑；但 open_again 仍弱。  
   - Select shop 五頻道後「願意進店」不是主阻塞；**題材專門／可發性**才是。

3. **日本市場訊號真實**  
   - 週報 country Japan 居首；財經／選品應跟美＋日，**不是**台港工業敘事當主推。

4. **產品命題改正**  
   - 舊：What happened today?（資訊發現／像 Yahoo News）  
   - 新：What should I post today?（**Creator Topic Curator**／內容靈感）  
   - 成功＝「看到卡就想創作」，不是「用戶讀了主題」。

### 0.2 選題／搜尋邏輯（必改方向）

5. **不要先整條 crawler 重寫**；要加 **Trend Gate（輕量）**  
   - 現況＝RSS 角色配額 → 閘門 → `summary_flash`。  
   - 若對外說「因搜尋上升才出卡」，選卡層**必須**有真實搜尋證據；否則禁止該文案。

6. **Percentage＝真實搜尋熱度，不是 LLM 意圖 mix**  
   - 正確：Google Trends／Rising（相對 search interest；分 geo）。  
   - 錯誤：AI 估「聯名 40%／科普 25%」卻標成「搜尋率」。  
   - **兩欄分開**：① 搜尋熱度％（有 evidence 才顯示）② 討論切角結構％（編輯用）。

7. **禁止假專業**  
   - 未接 Trends／GSC 前，**不得**寫「SUBU 搜尋上升所以給這張卡」。  
   - 無證據 → `evidence: none`／HOLD 分析層或只顯示 RSS 摘要。

8. **Posting Potential 取代 News Importance**（選卡主軸）  
   - 建議權重：**Posting 40%／Discussion 20%／SearchInterest 20%／Tension 10%／BrandSafe 10%**。  
   - Board 原案 Controversy 20% **過險** → 已下修並加安全閘（見 §3）。

9. **財經選品改正**  
   - 日額仍 6：定案 **`us_equity_feature: 3`／`jp_equity: 2`／`earnings_feature: 1`**。  
   - **`tw_equity` 不刪鍵、移出日額**（加／藏鐵律）。  
   - 少 MLCC／工業報告／台鏈電力主推；多零售投資者可討論事件（Nvidia／美股人物等），但要 **Tesla 級事件鏈**，禁喊單體。

10. **時尚選品改正**  
    - 少：時裝週、王室聖誕卡、純街拍「好看不能發」。  
    - 多：K-Beauty、病毒美容、可開箱／可示範趨勢；仍要 Trend 證據。

11. **亞洲娛樂**  
    - 最有 posting／討論潛力；可保留，但爭議題必須過 **BrandSafe／總編 HOLD**（誹謗／粉絲戰）。

### 0.3 分析品質（必改呈現）

12. **品牌優先，禁 AI 接龍**  
    - 每卡先答「這是誰？」；陌生品牌給 **類比＋為何不像**（例：SUBU ≠ Nike；≈ UGG／冬日 Crocs）。  
    - 成熟度：`legacy`／`mainstream`／`up-and-coming`／`niche-cult`／`comeback`。

13. **全卡對齊 Tesla 級「專業評價感」**  
    - 每卡必有：為何現在是題、品牌識字、搜尋證據欄、≥3 條因果／取捨／風險觀點、反對者可攻擊點。  
    - 禁止只堆形容詞或關鍵字清單。

14. **詳情「編輯觀點層」**（草圖）  
    - 區塊：為何給這張卡（大數據／SEO 敘事須有證據）／可吸引觀眾／可延伸討論與觀點／圖片／Gen 文。  
    - 頂列：一鍵發文｜使用 Video（zh／en／ja 循環）｜sign-in 可免費試 Gen po。  
    - 遵守規則 19：事實錨定 `summary_flash`；**不污染** Gen po 風格 prompt。

15. **教學循環影片**  
    - 中／英／日；不斷循環；目標＝吸引嘗試 Gen po（sign-in 試用）。  
    - 排在選題＋最小靈感層之後（非整站大改 UI）。

### 0.4 多代理編審（必改管線設計）

16. **不是五個頻道 agent 對每卡空跑**；定案職能：  
    - Trend Signal（真搜尋）  
    - Brand／Entity（類比）  
    - Channel Specialist ×5（**按 category 路由 1 個**）  
    - Creator Angle（可發鉤）  
    - Adversarial Verifier（質疑數據／主張）  
    - Chief Editor（出刊閘）  
    - Human exception（高風險抽查）

17. **反對者＋總編不可省**  
    - 反對者預設「說服我這是假的」；無 citation 的搜尋％刪除或降級。  
    - 總編 rubric 不過 → 分析區塊不亮（卡面可留 RSS）。

### 0.5 近兩週紀律與分期（必改節奏）

18. **近兩週主攻 Topic Quality／Selection／Creator Motivation**  
    - 不做：大改 onboarding、亂加功能、加 Ads 預算、改 Core KPI 定義。  
    - **修正 Board「14 天完全零 UI」**：允許詳情 **最小靈感層**（非大改版）。

19. **分期（文件閘門 → 改碼）**  
    - P0 本 MD（✅ 本檔）  
    - P1 財經／時尚選品權重（yaml／feed_roles；藏 tw；降王室／工業主推）  
    - P2 Trend evidence 接線（先讀、可 HOLD）  
    - P3 Posting Potential 分數＋多代理編審  
    - P3b 詳情最小靈感層＋i18n  
    - P4 教學片＋量測事件  
    - P5 Trend Gate 權重寫入 collector 選卡  

20. **量測仍走既有漏斗**  
    - `topic_open → generate_intent／g_post → external compose`；  
    - 不另發明 vanity「inspiration score」當唯一成功。

21. **文件同步**  
    - 工作記錄＋架構表 v8 鏈本 MD；**無獨立後台規格表（N/A）**。

---

## 1. 本週數據診斷（摘要）

| 訊號 | 本週（11-30～12-06）要點 | 解讀 |
|------|-------------------------|------|
| 逛卡 | dashboard 落地高；Tier A open_users↑ | 進店 OK |
| 再開 | open_again 仍低 | 專門／可發性不足 |
| 日本 | country 居首 | 選品跟市場 |
| Gen po | Mongo external compose **0**；g_post=staff | 靈感／動機斷層 |
| Ads | 不靠加預算 | 先改題與敘事 |

證據：週報 MD＋視覺 schema v1.2（橙／灰 WoW；含 g_post／漏斗／Tier A）。

---

## 2. 要不要重做搜尋？（獨立建議）

| 層 | 做什麼 | 優先 |
|----|--------|------|
| A. 選題分數＋Trend Gate | Posting Potential；真搜尋才宣稱「因上升出卡」 | **高** |
| B. 詳情最小靈感層＋品牌／觀點 | Tesla 級評價；Gen 入口 | **高**（最小 UI） |
| C. 財經／時尚角色權重 | us3／jp2／earnings1；藏 tw；降不可發題 | **中** |
| D. 整條 crawler／換主資料源 | 延後 | **低** |

---

## 3. Board Review（Gemini 2026-12-06）差分

### 同意
- 外部不想發 ≠ compose 壞掉  
- Curator／“What should I post today?”  
- 亞娛較有討論；財經太工業；時尚太新聞  
- 近兩週主攻選題品質  

### 不同意／已修正
- Controversy 20% → **Tension 10%＋BrandSafe 10%**（爭議可 HOLD）  
- 「14 天完全不改 UI」→ 允許 **最小靈感層**  
- 四維分數不可只靠 LLM 自問；Search 必須真數據  
- 財經熱搜化要防喊單；維持事件鏈專業感  

---

## 4. 前瞻架構（2025–26 調研後定案）

參考：Google Trends API alpha、Rising 派工、adversarial critic／Editor 投票（多代理新聞室）、Debate-Augmented RAG。

```text
RSS 角色配額
  → Entity／Brand
  → Trend Signal（真搜尋；geo 分欄）
  → Trend Gate（無證據可不亮「數據出卡」文案）
  → summary_flash
  → Channel Specialist（五選一路由）
  → Creator Angle
  → Adversarial Verifier
  → Chief Editor
  → 出卡＋分析區塊（或 HOLD 分析）
```

### Percentage 口徑（寫死）
- **搜尋熱度％**：Trends 相對 interest／WoW；須 `fetched_at`＋geo＋種子詞。  
- **討論切角％**：編輯結構，另欄。  
- 未接線：UI **不顯示**搜尋％長條，或明確 `pending_trends`。

---

## 5. 今日正式域示範（2026-12-07 一批 30 卡）

來源：`GET /api/v1/topics`；五頻道×6。每頻道 1 張「較可發」；搜尋％欄位誠實 `pending_trends`。

### 5.1 fashion · Sandy Liang × SUBU  
`topic_fashion_20261207160444_2`  
- 品牌：Sandy Liang＝可愛精緻 niche-cult（≠快時尚）；SUBU＝日系保暖拖鞋（≈UGG／冬日 Crocs，**≠Nike**）。  
- 搜尋證據：`pending_trends`（種子：`SUBU`、`Sandy Liang SUBU`、JP）。  
- 觀點（Tesla 尺）：二度聯名＝複利或疲勞，要比造型差異；$148 要回答值不值得；童年物時尚化適合 before／after；對日市場重「聯名增量」非科普 SUBU 本身。  
- 反對者：無 Trends 上升＝只是 RSS 撞上 Popbee。

### 5.2 food · Maggi 兩茶匙  
`topic_food_20261207160810_4`  
- 品牌：Maggi legacy；≈液態萬用提鮮（醬油／雞粉）；美區常 under-the-radar。  
- 搜尋：`pending_trends`。  
- 觀點：兩茶匙＝可複製單位＋失敗模式（過鹹）；跨文化「你家桌上的東西被當新發現」；九種配方＝在地化分析；內容要 A／B 燉鍋。  
- 反對者：勿寫成美國全面缺貨（無可得性證據）。

### 5.3 trend · Kindle Author Notes  
`topic_trend_20261207165640_0`  
- 品牌：Kindle mainstream；功能≈電子書導演評論軌（up-and-coming）。  
- 搜尋：`pending_trends`。  
- 觀點：彩蛋 vs 劇透要選邊；Goodreads 遷移＝平台依賴；自指 Alter Ego「貼文缺 Author Notes 層」；iOS 先上＝裝置落差角度。  
- 反對者：Breakout 48h 回落陷阱。

### 5.4 entertainment · Gary／Running Man  
`topic_entertainment_20261207173929_0`  
- 品牌：韓綜 legacy → 生活 YouTuber comeback 樣本。  
- 搜尋：`pending_trends`（KR／JP）。  
- 觀點：坦白失望＝高信任素材；百萬訂閱＝KPI 轉換；家庭日常 vs 表演人設；冷啟動要品牌識字。  
- 反對者：人氣下滑若無公開指標須標「自述」。

### 5.5 finance · Tesla × SpaceX 合併告吹（標竿）  
`topic_finance_20261207161811_0`  
- 為何專業：談判終止 → 估值／利益衝突 → TSLA −11.8% → 分析師引述（事件鏈硬）。  
- 搜尋：`pending_trends`（加分）；事件鏈已支撐「為何報導」。  
- 觀點：策略合理≠價格可談；治理透明度；股價兩種讀法；講「複雜交易死因」非複誦快訊。  
- 反對者：禁投資建議口吻。

### 5.6 反面教材  
`topic_finance_20261207175345_0` 經濟日報台鏈電力 → interesting but not postable（對日弱、像財經轉載）→ 支撐藏 `tw_equity`。

草圖（對話附圖）：詳情頂列一鍵｜Video｜原文｜討論觀點三塊｜圖｜Gen。本環境未另存原圖檔；實作時以本節＋產品稿為準。可選路徑：`docs/planning/assets/`（待補檔）。

---

## 6. 明確不做

- 捏造搜尋上升／無證據顯示搜尋％  
- 無閘爭議炒作當主推  
- 大改 onboarding／亂加功能／加 Ads 預算  
- 改 Core KPI 定義  
- 新建「後台規格表」（**N/A**）  
- 污染 Gen po 風格 prompt（規則 19）

---

## 7. 下一步（改碼前）

1. CEO 確認 §0 改正總表與評分權重。  
2. P1：yaml／`feed_roles` 財經日額 us3／jp2／earnings1（藏 tw）。  
3. P2：Trends／Rising 證據讀取設計（失敗則 HOLD）。  
4. 再進 P3 多代理＋最小靈感層。

---

*最後更新：2026-12-08 · 彙整對話改正清單＋Board 差分＋五卡示範＋多代理定案*
