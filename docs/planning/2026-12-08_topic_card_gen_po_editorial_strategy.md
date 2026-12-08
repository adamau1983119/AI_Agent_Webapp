# Topic Card／Gen po／編輯分析策略（2026-12-08）

> **狀態**：策略文件（本輪只落文件；未改產品碼／i18n／按鈕／產卡 yaml）  
> **分支**：`cursor/ga4-sa-reconnect-c792`（PR #160）  
> **關聯**：週報 [`docs/evidence/marketing/2026-11-30_week_report.md`](../evidence/marketing/2026-11-30_week_report.md) · Select shop [`2026-11-27_topic_card_select_shop_strategy.md`](./2026-11-27_topic_card_select_shop_strategy.md) · Board Review（Gemini 2026-12-06，見 §3）  
> **後台規格表**：無獨立檔（**N/A**）；產卡 SoT＝架構表 v8 Select shop 節＋`topic_generation.yaml`＋`feed_roles.py`

---

## 0. 先前討論「需要改正」總表（防漏清單 · 2026-12-08 全量）

> **單一 SoT**：改碼／寫文件／做樣品前**必須整表對完**。執行 SoT 另見 [`2026-12-08_topic_card_inspiration_phasing_checklist_python.md`](./2026-12-08_topic_card_inspiration_phasing_checklist_python.md)。

### A. 口徑與產品命題

1. **外部 compose＝0 ≠ compose 壞掉** — staff 測了 7 次；真問題是外部**不想發**（inspiration）。  
2. **逛卡 OK、可發性不足** — open 有、open_again／compose 弱。  
3. **日本訊號** — 選品跟美＋日，勿主推台港工業敘事。  
4. **命題** — What should I post today?（Curator），不是 Yahoo News。  
5. **Board 同意選題為主**；不同意 Controversy 20% 與「14 天完全零 UI」— 改 Tension10＋BrandSafe10；允許最小靈感層。

### B. 選題／搜尋

6. **勿整條 crawler 重寫**；加輕量 **Trend Gate**。  
7. **％＝真實搜尋熱度**（Trends）；與「討論切角％」分欄；禁 LLM 假搜尋率。  
8. **禁假專業** — 無 evidence 不得寫「因 SUBU 搜尋上升出卡」。  
9. **Posting Potential 分數** — 40／20／20／10／10。  
10. **財經** — us3／jp2／earnings1；**藏 tw**（不刪鍵）；Tesla 級事件鏈、禁喊單。  
11. **時尚** — 少王室／時裝週；多 K-Beauty／可示範；要 Trend 證據。  
12. **亞娛** — 可推；爭議過 BrandSafe／總編 HOLD。

### C. 分析品質／詳情 UI

13. **品牌優先** — 類比＋不像誰＋成熟度；禁接龍。  
14. **Tesla 級評價** — 因果／取捨／風險；禁形容詞牆。  
15. **靈感＝4 部份** — ①品牌 ②搜尋／為何給卡 ③觀眾 ④觀點。  
16. **文案結構** — 每部份＝**標題＋一句導語＋3～5 專業列點**；禁半段半點含糊體。  
17. **圖文並陳** — 左縮圖＋右導語／列點；圖用題卡既有圖。  
18. **sticky 凍結** — 教學 video＋一鍵出 post 置頂；往下捲仍見。  
19. **一鍵語意凍結** — 扣點／OneTap 功能不改，只改置頂可見性。  
20. **下方內容不變** — 尤指**相關／推薦文章**三卡不刪不重排。  
21. **字體色** — 底 `#FAF9F7`；Cormorant 標題；Montserrat 內文；primary `#6366F1`；一鍵 purple→indigo。  
22. **RWD** — 375 直向堆疊 sticky；平板偏直向；桌面兩欄；sticky 對 MainLayout `main`；測 375／768／1024。

### D. 教學片

23. **片＝One-tap how-to**（非策略簡報）；弧線 sign-in→一鍵→Download。  
24. **語系** — `zh-TW`＋`en` 先共用 `CN AND ENG.MP4`；繁中後補；`ja`＝`JP.MP4`。

### E. 雙管線／後台 AI

25. **公眾卡＋我的頻道卡同輪盤點** — TopicCollector 與 channel_collector／同一 TopicDetail。  
26. **多代理** — Trend→Brand→頻道路由專家→Creator Angle→Adversarial→Editor（非五 agent 空跑）。  
27. **DeepSeek** — 另開分析服務；**JSON schema**（title／lead／bullets）；Verifier；失敗 HOLD；**Gen po 只吃 summary_flash**（規則 19）。

### F. 寫碼前紀律

28. **P0 先凍結** — yaml／roles／robots／health 入 Git（不含 `.env`／個資）；可選 Mongo 去個資另開。  
29. **GSC／robots 全程零動**。  
30. **README 門禁** — 規則 8／13／17／19；i18n 三語；testid；原子化一 Phase 一事；Python checklist 必跑。  
31. **量測** — `topic_open → intent／g_post → external compose`；不另發明 vanity score。  
32. **不做** — 加 Ads、改 Core、新建後台規格表（N/A）、開 `generate_content=true`。  
33. **分期對齊 Phasing 檔** — P0 凍結／GSC → P1 選品 → P2 Trends → P3 DeepSeek 多代理 → P4 詳情 sticky＋靈感 UI／i18n／RWD → P5 教學片掛載 → P6 Trend Gate 入選卡。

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

## 7. 狀態與下一步（對齊 Phasing · 2026-12-08）

| Phase | 狀態 | 備註 |
|-------|------|------|
| **P0** | **DONE** | #161 合 main；freeze 可還原 |
| **P1** | **DONE** | us3／jp2／earnings1；藏 tw；時尚軟降權 |
| **P2** | **DONE（stub）** | schema＋HOLD；**OPEN**：真 Trends API |
| **P3** | **DONE** | JSON＋Verifier＋API |
| **P4** | **DONE（碼）** | sticky video＝全卡；靈感 4 塊＝**僅新管線**；**OPEN**：CEO RWD |
| **P5** | **DONE** | `frontend/public/howto/*.mp4` |
| **P6** | **DONE** | 公眾＋MC Gate |

**下一步**：PR #162 合 main → CEO 手測 RWD → 另開 Trends 真接線 Phase。

執行 SoT：[`2026-12-08_topic_card_inspiration_phasing_checklist_python.md`](./2026-12-08_topic_card_inspiration_phasing_checklist_python.md)。

---

*最後更新：2026-12-08 · P0–P6 碼／文件收口；OPEN＝Trends 真 API＋CEO RWD*
