# Select shop — 原子化 Phasing ＋ Checklist ＋ Python 門禁

> **日期**：2026-12-01（星期二 · HKT）  
> **性質**：改碼執行 SoT（Checklist 收貨）  
> **對照**：[`2026-11-27_topic_card_select_shop_strategy.md`](./2026-11-27_topic_card_select_shop_strategy.md)（卡規／鐵律）· [`工作記錄.md`](../../工作記錄.md) · README 規則 8／13／17／19 · [`開發人員必讀規則.md`](../../開發人員必讀規則.md)  
> **狀態**：寫碼前閘門 ✅；**P0～P3** ✅（PR #151）；**P4**＝Welcome／日額 30／guest static（本輪）；**P5**＝robots curl ✅＋Day14 **PARTIAL**（無 GA4 憑證不虛報）；⚠️ 無獨立後台規格表（N/A）

---

## 0. 寫碼前閘門（必過才准改產品碼）

### 0.1 README／必讀對齊

| 項 | 狀態 |
|----|------|
| 開發人員必讀規則 0／0.5／5／17／19 | ✅ 2026-12-01 已讀 |
| README 規則 1～16、啟動檢查、禁 Mock／硬編碼 | ✅ |
| Git：非 main；feature＋PR | ✅ `cursor/select-shop-five-channels-55c0` |
| 工作記錄為日期 SoT；2026-12-01＝**星期二** | ✅ |
| 架構表 v8／按鈕測試 ID（Welcome）／品牌 Welcome 不改 Hero | ✅ |
| 規則 17 門禁指令已列入各 Phase | ✅ |
| 規則 19：`generate_content: false`＋`audit_topic_generation_pipeline` | ✅ |

### 0.2 系統兼容性盤點（三類→五類）

| 層 | 現況 | 改碼約束 |
|----|------|----------|
| 模型 | `topic.Category` 五鍵（加性） | 舊卡可讀；禁止砍鍵 |
| yaml | 五類各 count **6**；皆 `generate_content: false` | 禁止 `true`；總和 30 |
| 日額 | `_CATEGORIES` 五元；digest 後備跟函式 | 勿寫死 15 |
| 公開 feed | `feed_roles` 五類；RSS **只加不刪鍵** | fashion §5 新六角；舊角保留 |
| 付費／廣告 | `publish_gate`／`post_scan`／`boilerplate`＋`rss_license_status.yaml` | **不改閘門語意**；高付費牆源加／藏 |
| 前端型別 | Dashboard／Topics／API／Preferences 五類 | P3 已放寬；Preferences 三滑桿可暫留 |
| 文字／i18n | Welcome／dashboard 五名三語 | 只改 `t()`；zh-TW／en／ja 齊；禁硬編碼 |
| 按鈕 | `list-welcome-topics`／`link-mobile-topic`／landing CTA | 無新鈕則不動架構表 |
| 版面 | `max-w-md md:max-w-4xl`；lead `object-top` | **禁止回退** |
| Audit | pipeline 斷言五類／30／false | 每 Phase 複跑 |

### 0.3 文字統一性（定案顯示名）

| 鍵 | 繁中 | EN | JA |
|----|------|----|----|
| fashion | 時尚美妝 | Fashion & Beauty | ファッション＆ビューティー |
| food | 健康飲食 | Healthy Eating | 健康的な食 |
| trend | AI 科技趨勢 | AI Tech Trends | AIテクノロジートレンド |
| entertainment | 亞洲娛樂 | Asian Entertainment | アジアエンタメ |
| finance | 環球股市 | Global Finance | グローバル金融 |

觸及：`welcomeSample.themesIntro`、`dashboard.categoryList`、區塊標題鍵、`channels.category.*`。

### 0.4 工程鐵律（全程）

- GSC／robots／SEO **零動**
- 只 **加／藏**，不刪核心與舊鍵
- 選品＝軟加分／降權；硬擋僅明顯廣告；**付費牆／會員限定**沿用現有三關；**fail-open**；短額≠紅信
- 日額達成 > 精品完美
- `generate_content=false`；韓泰用英日中源；不做全站韓泰 UI
- 主題卡隱藏文＝`content_clean`／既有 `hide_card`；**禁止**發明新藏字邏輯

---

## 1. Phase 總覽

| Phase | 名稱 | 產出 | 進入下一 Phase |
|-------|------|------|----------------|
| **P0** | 文件入庫／checklist 增量 | 本檔含 §5 六角＋付費牆條款 | 可改碼 |
| **P1** | yaml／roles／Category（+fashion §5） | 五類×6；fashion 新六角 | 靜態＋unittest PASS |
| **P2** | 軟閘／付費牆／紅信 | fail-open；高付費牆加／藏 | unittest＋obs 靜態 PASS |
| **P3** | API／前端型別／i18n | 五類可篩；五名三語 | i18n 三門禁 PASS |
| **P4** | Welcome UI | 五區塊；欄寬／object-top | guest-entry＋手測 PASS |
| **P5** | 營運（可並行） | Day14＋GSC 入帳 | 工作記錄有證據 |

**禁止**：P1～P4 一次爆改；每 Phase 單獨可稽核；未過門禁不宣稱 PASS。  
**改碼分支**：`cursor/select-shop-five-channels-55c0`（PR #151）。

---

## 2. P0 — 文件／checklist 入庫

**原子步驟**
1. 確認策略 MD＋本檔齊（含 fashion §5 六角＋付費牆條款）。  
2. 對照策略 §5／§0.3／§0.6；不改 robots／GSC。  
3. 工作記錄註本輪增量。

**Checklist**
- [x] 本檔含 fashion `fashion_*`／`beauty_*` 六角與五頻道付費牆審核條款  
- [x] 對照策略 §5／§0.3／§0.6；不改 robots／GSC  
- [x] PR #150 文件線已合／本分支可讀策略＋本檔  

**指令**
```bash
rg -n "beauty_euus|paywall|partial_paywall|content_clean" docs/planning/2026-12-01_select_shop_phasing_checklist_python.md
git show HEAD:docs/planning/2026-12-01_select_shop_phasing_checklist_python.md | head -n 30
```

---

## 3. P1 — yaml／feed_roles／Category（加性）＋ fashion §5

**原子步驟**
1. `topic_generation.yaml`：五類各 **6**；皆 `generate_content: false`。  
2. 擴 `topic.Category`、`topic_day_hkt._CATEGORIES`、`rss_fetcher` 等（已完成則複核）。  
3. `feed_roles` 加 entertainment／finance；**fashion 加** `fashion_euus`／`fashion_kr`／`fashion_jpth`／`beauty_euus`／`beauty_kr`／`beauty_asia`；舊六角鍵保留。  
4. yaml＋`DEFAULT_ROLE_DISTRIBUTION`：fashion 日額只排新六角各 1。  
5. 補專源（只加）：Allure、BEAUTY美人圈、Coconuts Bangkok（泰英；Bangkok Post 451 改備援註記）、Glossy 等。  
6. digest 後備勿寫死 15；`audit_topic_generation_pipeline.py` 斷言五類／30／false。

**Checklist**
- [x] yaml 五×6；無 `generate_content: true`  
- [x] `_CATEGORIES`／Category 含五鍵；舊卡可讀  
- [x] `expected_topics_today()`＝30（跟 yaml）  
- [x] 舊 RSS 鍵未刪  
- [x] fashion active＝§5 新六角；舊角未刪  
- [x] 美妝專源已入池（非僅 Who What Wear／Refinery29 複用）  

**Python**
```bash
python scripts/audit_topic_generation_pipeline.py
PYTHONPATH=backend python3 -m unittest backend.tests.test_topic_daily_quota backend.tests.test_feed_roles
python scripts/validate_structure.py
```

---

## 4. P2 — 軟偏好＋廣告閘＋付費會員／付費牆＋紅信

**原子步驟**
1. 明顯廣告／垃圾 → 跳過換篇（fail-open）。  
2. 付費牆／會員限定全文：沿用 `topic_publish_gate`（`paywall_declared`、`/premium|subscribers|membership/`、`short_or_teaser`）＋`topic_post_scan`＋`article_boilerplate`（→ `content_clean`）。  
3. 五頻道 active RSS 對照 `rss_license_status.yaml`：high `partial_paywall`（WSJ／Economist）自**主角色隱藏／降備援**；BoF／WWD／Atlantic 降權；不刪鍵。  
4. §0.6 軟偏好＝排序；短額＝黃；系統故障才紅。  
5. **禁止**改 publish_gate／post_scan／boilerplate 閾值。

**Checklist**
- [x] 無「精品硬擋→短額紅信」路徑（短額＝黃燈／yellow_info）  
- [x] publish_gate／card_select 測試 PASS（基線）  
- [x] 五頻道 active 主池無「僅高付費牆單源」角色  
- [x] 隱藏文路徑仍為 `content_clean`／既有 hide；未發明新藏字邏輯  
- [x] publish_gate／post_scan／Popbee 會員剝除測試 PASS（門禁複跑）  

**Python**
```bash
PYTHONPATH=backend python3 -m unittest \
  backend.tests.test_topic_publish_gate \
  backend.tests.test_topic_card_select \
  backend.tests.test_topic_post_scan \
  backend.tests.test_popbee_extract_quality
python scripts/check_obs_traffic_light.py
python scripts/check_observability_static.py
```

---

## 5. P3 — API／前端契約＋i18n

**原子步驟**
1. topics API／前端型別放寬五類。  
2. 三語顯示名對齊 §0.3 表。  
3. 禁硬編碼；鍵齊 zh-TW／en／ja。  
4. **本輪 RSS／付費審核不改 i18n 鍵／不新增按鈕**。

**Checklist**
- [x] API 可篩五類  
- [x] i18n 三字典對齊；無裸 key  
- [x] Dashboard／Welcome 文案統一五名  
- [x] 本輪不因 RSS／閘審改 i18n 鍵／按鈕架構表  

**Python／前端**
```bash
python scripts/audit_project_i18n.py --strict
python -m unittest backend.tests.test_i18n_language_conversion
cd frontend && npm run build
```

---

## 6. P4 — Welcome UI

**原子步驟**
1. `WELCOME_CATEGORIES` 五鍵；每類 limit≈3（1 大＋2 小）。  
2. 導語／標題三語。  
3. **禁止**改 `max-w-md md:max-w-4xl`、lead `object-top`。  
4. **禁止**因 RSS／付費審核改 Welcome 結構。  
5. 擴 `check_v8_guest_entry_static.py` 斷言上述。

**Checklist**
- [x] 五區塊＋empty OK（`WELCOME_CATEGORIES` 五鍵；guest static PASS）  
- [x] 欄寬未回退；大卡人臉頂對齊（靜態鎖 `max-w-md md:max-w-4xl`／`object-top`；手測 viewport 待上線）  
- [x] 無新硬編碼；testid 沿用或雙表同步（i18n／guest static PASS）  
- [x] `EXPECTED_DAILY_TOPICS=30`；Dashboard 日額文案三語對齊；guest static 斷言日額  

**Python／指令**
```bash
python scripts/check_v8_guest_entry_static.py
python scripts/check_landing_bf_ui.py
python scripts/check_topic_core_regression.py
rg -n "max-w-md md:max-w-4xl" frontend/src/pages/Welcome.tsx
rg -n "object-top" frontend/src/components/topics/MobileTopicList.tsx
rg -n "WELCOME_CATEGORIES" frontend/src/components/topics/MobileTopicList.tsx
rg -n "EXPECTED_DAILY_TOPICS = 30" frontend/src/lib/topicDayHkt.ts
cd frontend && npm run build
```

---

## 7. P5 — 營運並行

**Checklist**
- [x] Day14 GA4 證據＋工作記錄結論（⚠️ **PARTIAL**：[`docs/evidence/marketing/2026-12-01_welcome_ga4_day14_status.md`](../evidence/marketing/2026-12-01_welcome_ga4_day14_status.md)；無憑證不虛報數值 PASS）  
- [x] GSC robots 驗證入帳（進行中自 2026-11-27；本輪 robots curl 複核 ✅；UI 結案待 info@）  
- [x] 正式域 robots 仍 `Allow: /`（只驗證；2026-12-01 curl API／www）  
- [x] 工作記錄一句：fashion §5 專門化＋五頻道付費／廣告對齊已入帳  
- [x] **並行量測門禁（2026-12-01 硬碟補登）**：五類正式域 Day0＋GA4 P0／P1／P2 清單／日收 — [`docs/marketing_ga4_p0_p1_p2_checklist.md`](../marketing_ga4_p0_p1_p2_checklist.md)、[`docs/evidence/marketing/2026-12-01_day_ops_ga4_p0_p1_p2.md`](../evidence/marketing/2026-12-01_day_ops_ga4_p0_p1_p2.md)（**不**擴 Core；P2 待合正式域）  
- [ ] （可選）抽樣 1～2 源：gate 對付費篇換篇／boilerplate 剝會員 CTA  

```bash
curl -sS https://api.ai-alterego.com/robots.txt | head
curl -sSI https://api.ai-alterego.com/robots.txt | tr -d '\r' | grep -i robots
```

---

## 8. 每 Phase 結束「最小綠燈」

```bash
python scripts/validate_structure.py
python scripts/audit_topic_generation_pipeline.py
python scripts/audit_project_i18n.py --strict
python -m unittest backend.tests.test_i18n_language_conversion
cd frontend && npm run build
```

| Phase | 額外 |
|-------|------|
| P1 | `test_topic_daily_quota`、`test_feed_roles`（含 fashion 新六角＋舊鍵保留） |
| P2 | publish_gate、post_scan、**popbee_extract_quality**、card_select、obs 靜態 |
| P3 | （已含 i18n 三門禁） |
| P4 | `check_v8_guest_entry_static`＋`rg` |
| P5 | 工作記錄證據句 |

---

## 9. 改碼時建議補腳本

| 腳本 | 用途 |
|------|------|
| 擴 `audit_topic_generation_pipeline.py` | 五類／各 6／false／總和 30 |
| 擴 `check_v8_guest_entry_static.py` | 五類、`object-top`、`md:max-w-4xl` |
| （可選）`scripts/check_select_shop_rss_license.py` | active URL 不在 blacklist；high partial_paywall 不得為角色唯一源 |
| （可選）`scripts/check_select_shop_static.py` | 一鍵 P1～P4 靜態防回歸 |

---

## 10. 下一工作句

```text
在 cursor/select-shop-five-channels-55c0：P4 EXPECTED_DAILY=30＋guest static；P5 Day14 PARTIAL＋robots curl；手測 Welcome 後 merge #151；不改閘門閾值／欄寬／object-top @AGENTS.md
```
