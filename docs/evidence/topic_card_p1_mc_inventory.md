# P1 MC 盤點（2026-12-08）

- `channel_collector` **不讀** `DEFAULT_ROLE_DISTRIBUTION`／公眾 yaml 日額；依頻道 `selected_feeds` RSS。
- 本輪：MC 寫入主題時已掛 **同一** `fetch_trend_evidence`＋`apply_trend_gate`＋`posting_potential_stub`（與公眾 TopicCollector 同輪）。
- **不加砍**用戶已選源；公眾財經藏 `tw_equity` **不影響** MC 已選台股源。
- 時尚軟降權經 `ScoringService`（公眾主路）；MC 主路多為 RSS 直寫，Trend Gate 已掛、軟降權不改 MC 扣點語意。
