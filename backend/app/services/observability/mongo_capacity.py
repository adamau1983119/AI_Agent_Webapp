"""Atlas M0 capacity + write probe for /health and red alerts. MD-M2 ≤150."""
from __future__ import annotations

import logging
import os
from datetime import datetime, timezone
from typing import Any, Dict

from app.database import get_database

JPEG_COLLECTION = "image_jpegs"

logger = logging.getLogger(__name__)

DEFAULT_LIMIT_GB = 0.5
WARN_PCT = 70.0
RED_PCT = 90.0
EST_BYTES_PER_CARD = 220_000
PROBE_COLL = "ops_write_probe"


def storage_limit_gb() -> float:
    raw = (os.getenv("MONGODB_STORAGE_LIMIT_GB") or str(DEFAULT_LIMIT_GB)).strip()
    try:
        return max(float(raw), 0.1)
    except ValueError:
        return DEFAULT_LIMIT_GB


def is_quota_error(exc: BaseException | str) -> bool:
    text = str(exc).lower()
    return "space quota" in text or "writes are blocked" in text


async def probe_writes(db) -> Dict[str, Any]:
    try:
        await db[PROBE_COLL].update_one(
            {"_id": "quota"},
            {"$set": {"ts": datetime.now(timezone.utc).isoformat()}},
            upsert=True,
        )
        return {"writes_ok": True, "writes_blocked": False, "write_error": ""}
    except Exception as exc:  # noqa: BLE001
        blocked = is_quota_error(exc)
        logger.warning("mongo write probe failed: %s", exc)
        return {
            "writes_ok": False,
            "writes_blocked": blocked,
            "write_error": str(exc)[:240],
        }


async def probe_mongo_capacity() -> Dict[str, Any]:
    """Used bytes follow Atlas quota: dataSize + indexSize. Never raises."""
    try:
        db = await get_database()
        stats = await db.command("dbStats")
        data_size = float(stats.get("dataSize") or 0)
        index_size = float(stats.get("indexSize") or 0)
        storage_size = float(stats.get("storageSize") or 0)
        used = data_size + index_size
        limit_gb = storage_limit_gb()
        limit_bytes = limit_gb * (1024**3)
        pct = round(100.0 * used / limit_bytes, 2) if limit_bytes else 0.0
        write = await probe_writes(db)
        topics_n = await db.topics.estimated_document_count()
        try:
            jpegs_n = await db[JPEG_COLLECTION].estimated_document_count()
        except Exception:
            jpegs_n = 0
        per_day = EST_BYTES_PER_CARD * 30
        free = max(limit_bytes - used, 0.0)
        headroom_days = round(free / per_day, 2) if per_day else 0.0
        over = used >= limit_bytes or pct >= RED_PCT
        warn = bool(write["writes_blocked"] or over or pct >= WARN_PCT or headroom_days < 1.0)
        red = bool(write["writes_blocked"] or over)
        reason = ""
        if write["writes_blocked"]:
            reason = "writes_blocked"
        elif over:
            reason = "quota_full"
        elif pct >= WARN_PCT:
            reason = f"used_pct>={WARN_PCT}"
        elif headroom_days < 1.0:
            reason = "headroom_days<1"
        return {
            "ok": True,
            "data_size_mb": round(data_size / (1024**2), 2),
            "index_size_mb": round(index_size / (1024**2), 2),
            "storage_size_mb": round(storage_size / (1024**2), 2),
            "used_mb": round(used / (1024**2), 2),
            "limit_gb": limit_gb,
            "used_pct": pct,
            "topics_est": int(topics_n),
            "jpegs_est": int(jpegs_n),
            "headroom_days": headroom_days,
            "writes_ok": write["writes_ok"],
            "writes_blocked": write["writes_blocked"],
            "write_error": write["write_error"],
            "warn": warn,
            "red": red,
            "warn_reason": reason,
        }
    except Exception as exc:  # noqa: BLE001
        logger.warning("mongo capacity probe failed: %s", exc)
        return {"ok": False, "warn": False, "red": False, "error": str(exc)[:200]}


def format_capacity_digest_line(blob: Dict[str, Any] | None) -> str:
    if not blob or not blob.get("ok"):
        return "Mongo容量：探針失敗或略過"
    flag = "（紅）" if blob.get("red") else ("（黃）" if blob.get("warn") else "")
    blocked = "寫入封鎖" if blob.get("writes_blocked") else "寫入正常"
    return (
        f"Mongo容量：{blob.get('used_pct')}%／限{blob.get('limit_gb')}GB；"
        f"{blocked}；topics≈{blob.get('topics_est')} jpegs≈{blob.get('jpegs_est')}；"
        f"預估可撐{blob.get('headroom_days')}日{flag}"
    )
