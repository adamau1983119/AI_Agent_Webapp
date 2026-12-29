"""Login/register ledger + guest browse stitch. Failures never block auth. MD-M2."""
from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Any, Optional

from app.database import get_database

logger = logging.getLogger(__name__)

EVENTS = frozenset({"register", "login", "verify_email", "oauth_login"})
METHODS = frozenset({"password", "google"})
_BROWSE_RE = re.compile(r"^guest_[A-Za-z0-9_\-]{1,72}$")


def sanitize_browse_id(raw: Optional[str]) -> Optional[str]:
    text = (raw or "").strip()
    if not text or not _BROWSE_RE.match(text):
        return None
    return text


def browse_id_from_request(request: Any, body_id: Optional[str] = None) -> Optional[str]:
    header = ""
    try:
        header = request.headers.get("X-Browse-Id") or ""
    except Exception:
        header = ""
    return sanitize_browse_id(body_id) or sanitize_browse_id(header)


async def record_auth_event(
    user_id: str,
    event: str,
    method: str,
    browse_id: Optional[str] = None,
) -> None:
    uid = (user_id or "").strip()
    if not uid or event not in EVENTS or method not in METHODS:
        return
    bid = sanitize_browse_id(browse_id)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    try:
        db = await get_database()
        doc = {
            "user_id": uid,
            "event": event,
            "method": method,
            "created_at": now,
        }
        if bid:
            doc["browse_id"] = bid
        await db.auth_events.insert_one(doc)
        if bid and event in {"login", "oauth_login", "register"}:
            await db.browse_links.update_one(
                {"guest_id": bid, "user_id": uid},
                {"$setOnInsert": {"guest_id": bid, "user_id": uid, "linked_at": now}},
                upsert=True,
            )
    except Exception as exc:
        logger.warning("auth_event skipped user=%s event=%s: %s", uid, event, exc)


async def stitch_browse(user_id: str, browse_id: Optional[str]) -> None:
    """Link guest browse id to a signed-in account without rewriting history."""
    uid = (user_id or "").strip()
    bid = sanitize_browse_id(browse_id)
    if not uid or not bid:
        return
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    try:
        db = await get_database()
        await db.browse_links.update_one(
            {"guest_id": bid, "user_id": uid},
            {"$setOnInsert": {"guest_id": bid, "user_id": uid, "linked_at": now}},
            upsert=True,
        )
    except Exception as exc:
        logger.warning("browse stitch skipped user=%s: %s", uid, exc)
