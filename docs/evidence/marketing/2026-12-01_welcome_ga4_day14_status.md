# Welcome GA4 Day14 狀態入帳（P5）

> **撰寫**：2026-12-01（星期二 · HKT）  
> **對照**：[`docs/marketing_welcome_ga4_measurement.md`](../../marketing_welcome_ga4_measurement.md) Day14 模板  
> **改版日**：2026-11-12（PR #132～#136）  
> **名義 Day14**：2026-11-26（星期四）  
> **性質**：營運入帳；**非**完整 Data API 前後窗重拉

## 1. 本環境限制

- Cloud Agent 環境 **無** `backend/.env`／`GA4_PROPERTY_ID`／`GOOGLE_APPLICATION_CREDENTIALS` → **無法**執行 `marketing_period_fetch_ga4*.py` 重取 14 日窗。
- 因此 **不得**勾 Day14 模板為數值 PASS（禁止模糊驗收／假數）。

## 2. 已有可稽核片段（不另造數）

| 來源 | 窗 | 可用一句 |
|------|----|----------|
| [`2026-11-16_welcome_ga4_midcheck.md`](./2026-11-16_welcome_ga4_midcheck.md) | 前 11-02～11、後 11-12～15 | 落地改偏 `/dashboard`；`welcome_cta_click`＝1；`sign_up` 後窗 0；**樣本不足僅觀察** |
| 工作記錄 2026-11-23 週報 11-16～22 | 改版後第 5～11 日 | sessions **26**／engaged **11**；落地 **`/dashboard` 22**；GA4 `sign_up` **0**／`generate_post` **5**；Mongo 新客 **1** |
| 工作記錄／架構表 | 2026-11-27 | GSC「robots 封鎖」**驗證已開始**；API／www `robots.txt`＝`Allow: /` |

## 3. Day14 模板（誠實空白）

```text
Welcome GA4 Day14（HKT 2026-11-12～2026-11-25 名義）：
- landing /welcome sessions／engaged：前 __ → 後 __（本輪未重拉）
- welcome_cta_click hero_start／offer_register：__／__（本輪未重拉 Explore）
- guest_charge_cta_click register：__
- ga4 sign_up：前 __ → 後 __（已知片段：中檢後窗 0；11-16～22 週 0）
- Mongo external_new_users：前 __ → 後 __（11-16～22 週新客 1）
- 一句結論：⏳ BLOCK／未完整取數 — 既有片段偏「逛卡（dashboard 落地）成功、註冊未動」；正式判決待 info@ 重跑 Data API／Explore
```

## 4. GSC／robots（本輪可驗）

| 項 | 結果（2026-12-01 HKT） |
|----|------------------------|
| `curl https://api.ai-alterego.com/robots.txt` | `User-agent: *`／`Allow: /` |
| 回應頭 | `x-robots-tag: noindex, nofollow`（API 預期） |
| `curl https://www.ai-alterego.com/robots.txt` | `Allow: /`＋Sitemap |
| GSC UI「robots 封鎖」結案截圖 | ➖ 需使用者／info@；本輪只複核正式域 |

## 5. P5 勾選建議

| Checklist | 狀態 |
|-----------|------|
| Day14 GA4 證據＋工作記錄結論 | ⚠️ **PARTIAL**：本檔入庫；**非**數值 PASS |
| GSC robots 驗證入帳 | ⚠️ **進行中**（2026-11-27 起）＋本輪 robots curl ✅ |
| 正式域 robots 仍 `Allow: /` | ✅ |
