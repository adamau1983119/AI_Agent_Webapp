# 週報狀態 · 2026-11-30～12-06（HKT）

> 建立：2026-12-07（一）· Cloud Agent · Asia/Hong_Kong

## 週窗

- `period-start`＝**2026-11-30**
- `period-end`＝**2026-12-06**
- SoT：`docs/marketing_weekly_ops_runbook.md`

## 已完成

| 步驟 | 狀態 | 證據 |
|------|------|------|
| Ads handfill | ✅ | [`2026-11-30_ads.json`](./2026-11-30_ads.json)：spend **11.97**／clicks **17**／impr **496**（UI 截圖定稿；`source=ads_handfill`） |

## 阻塞（本環境）

| 步驟 | 狀態 | 原因 |
|------|------|------|
| Mongo `counts` | ❌ | 無 `backend/.env` → 缺 `MONGODB_URL`／`MONGODB_DB_NAME` |
| GA4 events／traffic | ❌ | 缺 `GA4_PROPERTY_ID` 注入＋`GOOGLE_APPLICATION_CREDENTIALS` SA JSON（Property 已知 **557136140**） |
| assemble／draft／upsert | ⏳ | 依賴上列 |
| Sheet／visual 全套 | ⏳ | 依賴上列 |

## 已知可寫入 `.env` 的非密值

```env
GA4_PROPERTY_ID=557136140
GA4_PROVISIONAL=false
MONGODB_DB_NAME=ai_agent_webapp
```

密鑰（`MONGODB_URL`、SA JSON）須由操作者寫入本 VM `backend/.env`／金鑰檔；**勿貼聊天**。Atlas Network Access 須放行本 Agent。

## 與自訂窗關係

- 既有自訂窗 **11/23～12/02**（硬碟補登）≠ 本標準週；本檔只追 **11-30～12-06**。
