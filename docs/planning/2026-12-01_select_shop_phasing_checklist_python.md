# Select shop — 原子化 Phasing ＋ Checklist ＋ Python 門禁

> **日期**：2026-12-01（星期二 · HKT）  
> **性質**：改碼執行 SoT（Checklist 收貨）；**本檔不改產品碼**  
> **對照**：[`2026-11-27_topic_card_select_shop_strategy.md`](./2026-11-27_topic_card_select_shop_strategy.md)（卡規／鐵律）· [`工作記錄.md`](../../工作記錄.md) · README 規則 8／13／17／19 · [`開發人員必讀規則.md`](../../開發人員必讀規則.md)  
> **狀態**：寫碼前閘門 ✅；**P0**＝merge PR #150；**P1～P4** 改碼未開始

---

## 0. 寫碼前閘門（必過才准改產品碼）

### 0.1 README／必讀對齊

| 項 | 狀態 |
|----|------|
| 開發人員必讀規則 0／0.5／5／17／19 | ✅ 2026-12-01 已讀 |
| README 規則 1～16、啟動檢查、禁 Mock／硬編碼 | ✅ |
| Git：非 main；feature＋PR | ✅ `cursor/docs-md-audit-2026-11-27-55c0`（文件）；改碼另開分支 |
| 工作記錄為日期 SoT；2026-12-01＝**星期二** | ✅ |
| 架構表 v8／按鈕測試 ID（Welcome）／品牌 Welcome 不改 Hero | ✅ |
| 規則 17 門禁指令已列入各 Phase | ✅ |
| 規則 19：`generate_content: false`＋`audit_topic_generation_pipeline` | ✅ |

### 0.2 系統兼容性盤點（三類→五類）

| 層 | 現況 | 改碼約束 |
|----|------|----------|
| 模型 | `topic.Category` 僅 fashion／food／trend；channel 已有 finance／entertainment | 擴 topic Category **加性**；舊卡可讀 |
| yaml | 三類各 count **5**（日額 15）；皆 `generate_content: false` | 五類各 **6**；禁止 `true` |
| 日額 | `topic_day_hkt._CATEGORIES` 三元；digest 後備 `expected=15` | 擴五元；後備跟函式 |
| 公開 feed | `rss_fetcher`／repo counts 三類 | 同步五類；RSS **只加不刪鍵** |
| 前端型別 | Dashboard／Topics／API／Preferences 等三元聯集 | P3 放寬；Preferences 三滑桿可暫留 |
| 文字／i18n | Welcome／dashboard 舊三名 | 只改 `t()`；zh-TW／en／ja 齊 |
| 按鈕 | `list-welcome-topics`／`link-mobile-topic`／landing CTA | 無新鈕則不動架構表 |
| 版面 | `max-w-md md:max-w-4xl`；lead `object-top` | **禁止回退** |
| Audit | pipeline 腳本只印三類 | P1 擴斷言五類／30／false |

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
- 選品＝軟加分／降權；硬擋僅明顯廣告；**fail-open**；短額≠紅信
- 日額達成 > 精品完美（現況常湊不滿 15）
- `generate_content=false`；韓泰用英日中源；不做全站韓泰 UI

---

## 1. Phase 總覽

| Phase | 名稱 | 產出 | 進入下一 Phase |
|-------|------|------|----------------|
| **P0** | 文件入 main | merge #150 | main 可見策略＋本檔 |
| **P1** | yaml／roles／Category／digest | 五類×6；期望跟 yaml | 靜態＋unittest PASS |
| **P2** | 軟閘／紅信語意 | fail-open；短額黃訊 | unittest＋obs 靜態 PASS |
| **P3** | API／前端型別／i18n | 五類可篩；五名三語 | i18n 三門禁 PASS |
| **P4** | Welcome UI | 五區塊；欄寬／object-top | guest-entry＋手測 PASS |
| **P5** | 營運（可並行） | Day14＋GSC 入帳 | 工作記錄有證據 |

**禁止**：P1～P4 一次爆改；每 Phase 單獨 commit；未過門禁不進下一 Phase。  
**改碼分支**：`cursor/select-shop-feed-*-55c0`（自 merge 後 `main` 切出）。

---

## 2. P0 — 文件入 main

**原子步驟**
1. 確認策略 MD＋本檔齊。  
2. merge **PR #150** → `main`。  
3. 工作記錄註「#150 已合」。

**Checklist**
- [ ] PR #150 merge  
- [ ] `main` 可讀本檔與策略檔  

**指令**
```bash
git fetch origin main
git show origin/main:docs/planning/2026-12-01_select_shop_phasing_checklist_python.md | head -n 20
```

---

## 3. P1 — yaml／feed_roles／Category（加性）

**原子步驟**
1. `topic_generation.yaml`：五類各 **6**；皆 `generate_content: false`。  
2. 擴 `topic.Category`、`topic_day_hkt._CATEGORIES`、`rss_fetcher` 等。  
3. `feed_roles` 加 entertainment／finance；收窄舊三角（藏勿刪）。  
4. 補 RSS 缺口（只加）。  
5. digest 後備勿寫死 15。  
6. 擴 `audit_topic_generation_pipeline.py` 斷言五類／30／false。

**Checklist**
- [x] yaml 五×6；無 `generate_content: true`  
- [x] `_CATEGORIES`／Category 含五鍵；舊卡可讀  
- [x] `expected_topics_today()`＝30（跟 yaml）  
- [x] 舊 RSS 鍵未刪  

**Python**
```bash
python scripts/audit_topic_generation_pipeline.py
python -m unittest backend.tests.test_topic_daily_quota backend.tests.test_feed_roles
python scripts/validate_structure.py
```

---

## 4. P2 — 軟偏好＋廣告閘＋紅信

**原子步驟**
1. 明顯廣告／垃圾 → 跳過換篇（fail-open）。  
2. 策略 §0.6 軟偏好＝排序，不拒稿短額。  
3. 短額 → 黃／資訊；系統故障才紅。

**Checklist**
- [x] 無「精品硬擋→短額紅信」路徑（短額＝黃燈／yellow_info）  
- [x] publish_gate／card_select 測試 PASS  

**Python**
```bash
python -m unittest backend.tests.test_topic_publish_gate backend.tests.test_topic_card_select backend.tests.test_topic_post_scan
python scripts/check_obs_traffic_light.py
python scripts/check_observability_static.py
```

---

## 5. P3 — API／前端契約＋i18n

**原子步驟**
1. topics API／前端型別放寬五類。  
2. 三語顯示名對齊 §0.3 表。  
3. 禁硬編碼；鍵齊 zh-TW／en／ja。

**Checklist**
- [x] API 可篩五類  
- [x] i18n 三字典對齊；無裸 key  
- [x] Dashboard／Welcome 文案統一五名  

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
4. 擴 `check_v8_guest_entry_static.py` 斷言上述。

**Checklist**
- [x] 五區塊＋empty OK（`WELCOME_CATEGORIES` 五鍵；guest static PASS）  
- [x] 欄寬未回退；大卡人臉頂對齊（靜態鎖 `max-w-md md:max-w-4xl`／`object-top`；手測 viewport 待上線）  
- [x] 無新硬編碼；testid 沿用或雙表同步（i18n／guest static PASS）  


**Python／指令**
```bash
python scripts/check_v8_guest_entry_static.py
python scripts/check_landing_bf_ui.py
rg -n "max-w-md md:max-w-4xl" frontend/src/pages/Welcome.tsx
rg -n "object-top" frontend/src/components/topics/MobileTopicList.tsx
rg -n "WELCOME_CATEGORIES" frontend/src/components/topics/MobileTopicList.tsx
cd frontend && npm run build
```

---

## 7. P5 — 營運並行

**Checklist**
- [ ] Day14 GA4 證據＋工作記錄結論  
- [ ] GSC robots 驗證入帳  
- [x] 正式域 robots 仍 `Allow: /`（只驗證；2026-12-01 curl API／www）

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
| P1 | `test_topic_daily_quota`、`test_feed_roles` |
| P2 | publish_gate、card_select、obs 靜態 |
| P3 | （已含 i18n 三門禁） |
| P4 | `check_v8_guest_entry_static`＋`rg` |

---

## 9. 改碼時建議補腳本

| 腳本 | 用途 |
|------|------|
| 擴 `audit_topic_generation_pipeline.py` | 五類／各 6／false／總和 30 |
| 擴 `check_v8_guest_entry_static.py` | 五類、`object-top`、`md:max-w-4xl` |
| （可選）`scripts/check_select_shop_static.py` | 一鍵 P1～P4 靜態防回歸 |

---

## 10. 下一工作句

```text
merge PR #150；另開 cursor/select-shop-feed-*-55c0；嚴格依本檔 P1→P4 原子化；每 Phase 跑 Python 門禁；Welcome 鎖欄寬＋object-top @AGENTS.md
```
