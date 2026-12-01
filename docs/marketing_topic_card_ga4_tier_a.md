# Topic Card · GA4 Tier A 量測（開卡／再開／回訪）

> **日期**：2026-11-23  
> **範圍**：CEO Tier A only（Gap #1／#2／#3）  
> **合約**：[`marketing_analytics_ai_contract.md`](./marketing_analytics_ai_contract.md) — Core 人數卡／`fetch_ga4` EVENTS **不改**  
> **Measurement ID**：`G-F38Q4L6CPV`

---

## 商業問題（給 Gemini）

週報已回答「有沒有人進店」。Tier A 補：

1. 有沒有打開主題卡？→ `topic_open`
2. 同一工作階段有沒有再開第二張？→ `topic_open_again`
3. 會不會回來？→ GA4 留存 7／14／30（層 A 後台，無新事件）

**North star（下 30 日）**：Return Visitor，不是 Sign Up。  
**延後**：feature_interest、深度停留、完整付費漏斗、Category 儀表板（Tier B／C）。

---

## 層 A — GA4 後台（零改碼 · 手做清單）

1. 確認 Internal Traffic＝**排除**＋**有效**（`staff-office`／`staff-home`）。
2. **探索 → 路徑探索**：`page_path` 含 `/dashboard` → `/topics/`。
3. **探索 → 留存／同群組**：7／14／30 日回訪；維度加「工作階段來源／媒介」（Ads／自然／直接粗分）。
4. **不要**把 Ads 優化改成 Sign Up；新事件觀察 **≥7 日** 再考慮 Key event。

---

## 站內 Mongo 補數（週報視覺 · 2026-11-23）

在 GA4 事件上線前／並行，週報第四列可用 **Mongo `interactions`**（`comment=topic_open`／`topic_next`，排除員工，保留 `guest_*`）：

```bash
python scripts/marketing_period_fetch_tier_a.py \
  --period-start 2026-11-16 --period-end 2026-11-22 \
  --out docs/evidence/marketing/2026-11-16_tier_a.json
python scripts/marketing_period_render_visual.py \
  --period-start 2026-11-16 --prev-start 2026-11-09 \
  --out docs/evidence/marketing/ops_weekly_visual_2026-11-22.html
```

- `topic_open`＝期間開卡次數  
- `topic_open_again`＝同 browse id 再開不同卡＋`topic_next`  
- `return_visitor_7d`＝本期有開卡且前 7 日也曾開卡的 id 數  

**不**進 Core；GA4 部署後可對帳，不必等 GA4 才填視覺。

### 可信度 caveat（2026-11-23）

- 次數＝事件筆數，可能曾因 `TopicDetail` **language 依賴**重打而偏高（上週 73 vs ~24 sessions）。  
- **已修**：開卡只依 `topic id` 觸發；語系切換不再多記一筆。歷史週不重算。  
- 站約 **7 週**：再開／回訪為 0＝過早下「無價值」結論；用 30～90 日趨勢。

---

## 層 B — 程式事件（已實作）

| 事件 | 參數 | 觸發 | 檔案 |
|------|------|------|------|
| `topic_open` | `topic_id`、`topic_category`（可選）、`language`（可選） | 進入 Topic Detail 且 topic 已載入 | `TopicDetail.tsx` → `trackTopicOpen` |
| `topic_open_again` | `previous_topic`、`current_topic` | 同 tab session 內開了不同第二張卡 | `analytics.ts`（sessionStorage） |

- **Production-only**（`import.meta.env.PROD`）；本機 dev **不送**。
- **無 PII**（無 email／user id／完整 title）。
- **不**觸發 Ads conversion。
- Mongo `logTopicBrowse`（interactions）**保留**，與 GA4 並行。

### B1. GA4 後台（部署後 1～2 日）

1. Reports → Events：確認 `topic_open`／`topic_open_again` 出現。
2. 自訂維度 Event-scoped：`topic_id`、`topic_category`（參數名同左）；可選 `language`、`previous_topic`、`current_topic`。
3. **≥7 日不要**標為 Key event。

完整 P0／P1／P2（含 `topic_category_view`／`generate_intent`／`share_intent`）→ [`marketing_ga4_p0_p1_p2_checklist.md`](./marketing_ga4_p0_p1_p2_checklist.md)。  
**2026-12-01 日收**：[`evidence/marketing/2026-12-01_day_ops_ga4_p0_p1_p2.md`](./evidence/marketing/2026-12-01_day_ops_ga4_p0_p1_p2.md)（P0 維度＋Network `entertainment`＋P1 Day0）。

### B2. 正式域手測（部署後）

- 開 `https://www.ai-alterego.com/dashboard` → 點一張主題卡  
- DevTools Network：`collect` → `en=topic_open`、`ep.topic_id=…`、`ep.topic_category=…`（正式域五類 slug＝`fashion`／`food`／`trend`／`entertainment`／`finance`）  
- 再點另一張卡 → `en=topic_open_again`  
- 即時總覽可能因內部流量為 0；以 Network 為準  
- ✅ **2026-12-01**：開卡 `topic_entertainment_…` 已見 `ep.topic_category=entertainment`

---

## 刻意不做

- 不改 i18n／按鈕／版面／產卡／`generate_content`
- 不把新事件寫進 Core `schema_version`／週報人數卡
- 不做 30s／90s／scroll、feature_interest 全按鈕、完整 Register→Paid 漏斗
