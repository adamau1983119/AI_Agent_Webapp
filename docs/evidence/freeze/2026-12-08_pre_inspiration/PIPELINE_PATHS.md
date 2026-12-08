# 產卡管線路徑清單（公眾 × 我的頻道）— P0 凍結 2026-12-08

> 還原／對照用。本輪 **未改** 產品碼；僅盤點。

## 設定 SoT（已複製入本目錄）

| 檔 | 凍結檔 | sha256（寫檔時） |
|----|--------|------------------|
| `backend/config/topic_generation.yaml` | `topic_generation.yaml` | `436b0b962479e13329050c4c246b66e878590bba3df670fccefa7f2c919e0dba` |
| `backend/app/config/feed_roles.py` | `feed_roles.py` | `8fff5bbd2c7ec81031f85aeda1ad7bf26f9629490d9c8ff8304d21e8c2a57e3d` |

### `DEFAULT_ROLE_DISTRIBUTION` 摘錄（凍結當下）

- fashion：euus／kr／jpth／beauty×3 → 各 1（合計 6）
- food／trend：六角各 1
- entertainment：kdrama 2／kstar 2／jp_k 1／asia 1
- finance：**us 2／jp 2／tw 1／earnings 1**（P1 擬改 us3／jp2／earnings1、藏 tw）

### yaml 鐵律（凍結當下）

- 五頻道各日額 6；`generate_content: false`（全部）

## 公眾卡（Select shop／Dashboard／Welcome／TopicDetail）

| 層 | 路徑 |
|----|------|
| 收集器 | `backend/app/services/automation/topic_collector.py` |
| 排程 | `backend/app/services/automation/`（scheduler 觸發 topic collection） |
| 日額／yaml | `backend/config/topic_generation.yaml` |
| 角色 | `backend/app/config/feed_roles.py` |
| 摘要 | `backend/app/services/summarization/summary_flash_service.py` |
| 去重 | ContentDeduplicator（collector 內／相關 utils） |
| 閘門 | `topic_post_scan.py`、`test_topic_publish_gate.py` 對應服務、`article_boilerplate.py`、`topic_visible_floor.py` |
| API | `backend/app/api/v1/topics.py` |
| 前端列表 | `frontend/src/pages/Dashboard.tsx`、Welcome、TopicFilters／TodayTopics |
| 詳情 | `frontend/src/pages/TopicDetail.tsx` |
| 一鍵 | `frontend/src/components/features/OneTapPostPanel.tsx` |
| 門禁腳本 | `scripts/audit_topic_generation_pipeline.py`、`scripts/validate_structure.py` |

## 我的頻道卡（MC）

| 層 | 路徑 |
|----|------|
| 收集器 | `backend/app/services/channel_collector.py` |
| API | `backend/app/api/v1/` channels／my-channel |
| 前端 | CreateChannel／MyChannel；進詳情共用 `TopicDetail.tsx` |

## GSC／robots（凍結 curl 入本目錄）

| 證據 | 檔 |
|------|-----|
| www robots body | `robots_www.txt` |
| www headers | `robots_www_headers.txt` |
| api robots body | `robots_api.txt` |
| api headers | `robots_api_headers.txt`（含 `x-robots-tag: noindex, nofollow`） |
| health | `health.json` |

**鐵律**：後續 Phase **禁止**改 robots／sitemap／`RobotsTagMiddleware`／noindex 策略。

## 健康摘要（凍結當下）

- `database.status=connected`
- `topic_pipeline_version=8`；`scheduled_topic_collection=true`
- `topics_today.v8_count=30`／`expected=30`
- `ai_topic_translation=false`；DeepSeek flash／pro 已配置
