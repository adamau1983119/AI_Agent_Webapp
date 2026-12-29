# 證據：P0–P4 主題營運（容量／10 日／昨日後備／Dup）

- **日期**：2026-12-03（四）
- **分支**：`feature/v8-topic-ops-capacity-retention`
- **範圍**：不改日額 30、不改 `generate_content`、不改閘門閾值

| 項 | 實作 | 驗收 |
|----|------|------|
| P0 | 架構表 v8、工作記錄、obs 黃訊 | 文件 SoT |
| P1 | `topic_retention_cleanup` · yaml `retention_days=10` | unit config=10 |
| P2 | `mongo_capacity` → health／digest／traffic_light | unit 黃燈 |
| P3 | `topicFreshness` + banner 三語 | i18n strict／build |
| P4 | `reconcile_today_duplicates` after ensure | unit hide same URL |

**正式域待辦**：設 `MONGODB_STORAGE_LIMIT_GB`；合 PR 後看 digest 容量行與 `TOPIC_DUP_RECONCILE` log。
