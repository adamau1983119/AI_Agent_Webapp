"""Hard-delete expired topics and matching image_jpegs. MD-M2 ≤150."""
from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from app.database import get_database

JPEG_COLLECTION = "image_jpegs"

logger = logging.getLogger(__name__)


def topic_id_from_jpeg_id(image_id: str) -> Optional[str]:
    iid = str(image_id or "")
    if "_source_" in iid:
        return iid.rsplit("_source_", 1)[0] or None
    if "_repair_" in iid:
        return iid.rsplit("_repair_", 1)[0] or None
    return None


async def purge_topic_side_assets(db, topic_ids: List[str]) -> Dict[str, int]:
    if not topic_ids:
        return {"jpegs": 0, "translations": 0}
    jpeg_n = 0
    for tid in topic_ids:
        if not tid:
            continue
        rx = {"id": {"$regex": f"^{re.escape(str(tid))}(_source_|_repair_)"}}
        res = await db[JPEG_COLLECTION].delete_many(rx)
        jpeg_n += int(res.deleted_count or 0)
    tr = await db.topic_translations.delete_many({"topic_id": {"$in": topic_ids}})
    return {"jpegs": jpeg_n, "translations": int(tr.deleted_count or 0)}


async def purge_orphan_jpegs(db, *, limit: int = 500) -> int:
    topic_ids = {
        str(d.get("id"))
        async for d in db.topics.find({}, {"id": 1})
        if d.get("id")
    }
    deleted = 0
    cursor = db[JPEG_COLLECTION].find({}, {"id": 1})
    async for doc in cursor:
        image_id = str(doc.get("id") or "")
        topic_id = topic_id_from_jpeg_id(image_id)
        if not topic_id or topic_id in topic_ids:
            continue
        await db[JPEG_COLLECTION].delete_one({"id": image_id})
        deleted += 1
        if deleted >= limit:
            break
    return deleted


async def run_retention_cleanup(
    *,
    retention_days: int = 15,
    batch_size: int = 100,
) -> Dict[str, Any]:
    """Delete expired topics, their JPEGs/translations, then orphan JPEGs."""
    db = await get_database()
    cutoff = datetime.utcnow() - timedelta(days=max(1, int(retention_days)))
    total_topics = 0
    total_jpegs = 0
    total_tr = 0
    while True:
        cursor = db.topics.find({"generated_at": {"$lt": cutoff}}, {"id": 1}).limit(batch_size)
        ids = [str(d.get("id") or "") for d in await cursor.to_list(batch_size)]
        ids = [i for i in ids if i]
        if not ids:
            break
        side = await purge_topic_side_assets(db, ids)
        total_jpegs += side["jpegs"]
        total_tr += side["translations"]
        res = await db.topics.delete_many({"id": {"$in": ids}})
        total_topics += int(res.deleted_count or 0)
        logger.info(
            "retention batch topics=%s jpegs=%s translations=%s",
            res.deleted_count,
            side["jpegs"],
            side["translations"],
        )
    orphan_j = 0
    while True:
        n = await purge_orphan_jpegs(db, limit=batch_size * 5)
        orphan_j += n
        if n == 0:
            break
    total_jpegs += orphan_j
    report = {
        "retention_days": retention_days,
        "cutoff": cutoff.isoformat(),
        "topics_deleted": total_topics,
        "jpegs_deleted": total_jpegs,
        "orphan_jpegs_deleted": orphan_j,
        "translations_deleted": total_tr,
    }
    logger.info("retention cleanup done: %s", report)
    return report
