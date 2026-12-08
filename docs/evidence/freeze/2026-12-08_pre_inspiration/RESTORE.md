# 還原說明 — 2026-12-08 Topic Card 靈感前凍結（獨立包）

> **目的**：與週報／策略／PR #160 其他文件**分離**；即使大 PR 未合 `main`，只要本目錄（或下方 tag／獨立 PR）在遠端，即可還原「今日產卡＋robots／health 基線」。

## 本目錄含什麼（不含 `.env`／個資）

| 檔 | 用途 |
|----|------|
| `topic_generation.yaml` | 公眾產卡日額／`generate_content=false` |
| `feed_roles.py` | `DEFAULT_ROLE_DISTRIBUTION` 等角色配額 |
| `rss_license_status.yaml` | RSS 授權狀態快照（若有） |
| `robots_www.txt`／`robots_api.txt`＋ headers | GSC／robots **對照基線**（還原產品時**勿改**正式域 robots 語意） |
| `health.json` | 正式域 `/health` 當日摘要 |
| `PIPELINE_PATHS.md` | 公眾 × MC 路徑清單 |
| `RESTORE.md` | 本說明 |

## 如何還原設定檔（產品碼還原）

```bash
# 從本目錄覆寫回工作樹（請先開 feature 分支，勿直推 main）
cp docs/evidence/freeze/2026-12-08_pre_inspiration/topic_generation.yaml backend/config/topic_generation.yaml
cp docs/evidence/freeze/2026-12-08_pre_inspiration/feed_roles.py backend/app/config/feed_roles.py
# 可選：
# cp docs/evidence/freeze/2026-12-08_pre_inspiration/rss_license_status.yaml backend/config/rss_license_status.yaml
```

## 不依賴 PR #160 的還原入口

1. **獨立目錄**：`docs/evidence/freeze/2026-12-08_pre_inspiration/`（本 PR 只帶這包）  
2. **獨立 tag（含當時凍結 commit）**：`freeze/pre-topic-inspiration-2026-12-08`  
   ```bash
   git fetch origin tag freeze/pre-topic-inspiration-2026-12-08
   git checkout freeze/pre-topic-inspiration-2026-12-08 -- docs/evidence/freeze/2026-12-08_pre_inspiration/
   ```
3. **離線 tar**：同層 `../2026-12-08_pre_inspiration.tar.gz`（若已入庫）

## GSC 複核（還原後仍應零動 robots 程式）

```bash
diff -u docs/evidence/freeze/2026-12-08_pre_inspiration/robots_www.txt <(curl -sS https://www.ai-alterego.com/robots.txt)
curl -sSI https://api.ai-alterego.com/robots.txt | tr -d '\r' | grep -i 'x-robots-tag'
```

## 明確不含

- `.env`、SA JSON、OAuth refresh token  
- Mongo 會員／個資 dump（另開才做）  
- 產品碼變更、i18n、按鈕、Welcome 版面  

## 本機 hard disk 物理 Backup 路徑（CEO 指定 · 已核對）

```text
F:\Adam 2026\My project\AI_Agent_Webapp\backup 20261208\2026-12-08_AlterEgo_PHYSICAL_Backup.tar.gz
```

### 政策（2026-12-08 鎖定）

- **一份即可**：上述 tar＝P0 當日物理防衛快照；**不必**、**不要**每次文件小改就覆寫 hard disk。  
- 日常還原／對照以 **Git** 為準：`docs/evidence/freeze/2026-12-08_pre_inspiration/`、tag `freeze/pre-topic-inspiration-2026-12-08-pack`、PR #161。  
- 僅在 CEO **明示**再拍全新基線（例如大改產卡後另開 `backup YYYYMMDD`）才新增第二份；**禁止**助手主動要求覆寫既有 Backup。
