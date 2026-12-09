"""Strip share/nav chrome from extracted article text. MD-M2 ≤150."""
from __future__ import annotations

import re
from typing import Any, List

from app.utils.article_extract_quality import mega_menu_hits
from app.utils.staff_bio import drop_leading_staff_bios

_NOISE_LINE = re.compile(
    r"^(?:"
    r"facebook|whatsapp|instagram|pinterest|twitter|linkedin|threads|"
    r"advertisement|sponsored|advertiser content|"
    r"跳至分類[:：]?.*|jump to categor(?:y|ies)[:：]?.*|"
    r"jump to review|跳至評論|跳至評價|"
    r"your next read[:：]?.*|你的下一篇閱讀[:：]?.*|"
    r"last day to exhibit.*|book exhibit table.*|"
    r"disrupt doors open.*|register now\.?|"
    r"跳至主要內容|skip to(?:\s+the)?\s+main\s+content|"
    r"photo credit[:：]?.*|image credit[:：]?.*|圖片來源[:：]?.*|"
    r"photo(?:\s*:)?\s*courtesy(?:\s+of)?\b.*|"
    r"share this(?:\s+article)?(?:\s+on\b.*)?|分享此文|分享本文|分享到|"
    r"在.{1,24}上分享(?:此文)?|"
    r"以電子郵件分享.*|列印此文|print this(?:\s+article)?|"
    r"加入討論|關注我們|追蹤我們|follow us|"
    r"複製連結|copy link|comments?|save|"
    r"save to wishlist|add to (?:bag|cart|wishlist)|加入願望清單|"
    r"取得我們的\s*app|get our\s*app|"
    r"若你透過連結購買.*|vox media may earn|"
    r"點擊訂閱即表示.*|by submitting your email|"
    r"在 google 上將我們加入偏好來源|"
    r"add us (?:as a )?google preferred source|"
    r"add us to your preferred sources on google|"
    r"popbee\s+popbee\s+circle.*|city\s+guide\s+popcast|"
    r"join the conversation"
    r")$",
    re.I,
)
# Mid-article product chrome (delete line; do NOT replace _CUTOFF appendix semantics).
_INLINE_COMMERCE = re.compile(
    r"^(?:"
    r"shop|"
    r"(?:US\s*)?\$\s?\d[\d,]*(?:\.\d+)?(?:\s+[A-Z][A-Z0-9 &'’\-]{1,28})?"
    r")$",
    re.I,
)
_CUTOFF = re.compile(
    r"^(?:"
    r"選購.{0,48}|shop .{0,40}|shop the look|shop now|"
    r".{0,48}最新影片|latest videos|"
    r"探索更多|相關閱讀|相關文章|你可能也喜歡|延伸閱讀|"
    r"explore more|read more|related (?:stories|articles)|you may also like|"
    r"訂閱電子報|newsletter|訂閱我們的\s*newsletter|"
    r"most popular|editor.?s?\s*pick|see more:|wwd recommends|"
    r"儲存這篇文章|save this story|save story|"
    r"副購物編輯|shopping editor"
    r")$",
    re.I,
)
_CTA_PREFIX = re.compile(
    r"^(?:加入\s*popbee\s*會員|加入\s*popbee\s*circle|立即登記)",
    re.I,
)
_NOISE_EXACT = frozenset({
    "x", "facebook", "whatsapp", "instagram", "twitter", "pinterest",
    "advertisement", "share", "分享", "立即登記",
    "時尚", "配件", "美妝", "成衣", "美妝特輯", "商業", "零售",
    "fashion", "accessories", "beauty", "business", "retail",
    "ready to wear", "close",
})
_HANDLE = re.compile(r"^@[\w.]+$")
_PHOTO_BY = re.compile(r"^[\w\s.\-·'’]{2,40}/@[\w.]+$", re.I)
_ONLY_WRAP = re.compile(r"^[（(\[【「『）)\]】」』]+$")
_BODY_START = re.compile(r"[。．.!？?…]")
_NOISE_TOKENS = (
    "share", "social", "breadcrumb", "newsletter", "sharebar",
    "related-post", "related_post", "related-stories", "advert",
    "preferred-source", "affiliate", "commerce", "shop-the",
    "product-card", "product-widget", "product-module",
    "recirc", "video-playlist", "latest-video", "author-bio",
)
_BODY_MIN = 56
_SITE_TAIL = re.compile(
    r"\s\|\s*(Who What Wear|Vogue|WWD|Elle|Harper'?s Bazaar)\s*$",
    re.I,
)
_TOC_HEAD = re.compile(
    r"^(what is .+|how it works|my experience(?: and review)?|is the .+ worth it\??)$",
    re.I,
)
_TAG_RESIDUE = re.compile(
    r"data-(?:platform|analytics|action|mrf)|aria-label=|console\.error|\{alert\(|onclick=",
    re.I,
)


def _match_key(line: str) -> str:
    t = re.sub(r"^[（(\[【「『\s]+", "", line.strip())
    t = re.sub(r"[）)\]】」』\s]+$", "", t)
    return t.strip().rstrip("：:").strip()


def strip_boilerplate_nodes(soup: Any) -> None:
    if soup is None or not hasattr(soup, "find_all"):
        return
    for tag in list(soup.find_all(True)):
        cid = " ".join(tag.get("class") or [])
        tid = str(tag.get("id") or "")
        blob = f"{cid} {tid}".lower()
        if any(tok in blob for tok in _NOISE_TOKENS):
            tag.decompose()


def _is_inline_commerce(line: str, key: str) -> bool:
    if _INLINE_COMMERCE.match(line) or _INLINE_COMMERCE.match(key):
        return True
    if _NOISE_LINE.match(line) or _NOISE_LINE.match(key):
        # Only wishlist / jump-to-review / photo courtesy count as stack anchors.
        low = key.lower()
        return (
            "wishlist" in low
            or "jump to review" in low
            or "courtesy" in low
            or "願望清單" in key
            or "跳至評" in key
        )
    return False


def _is_chrome_line(line: str, key: str) -> bool:
    if line.lower() in _NOISE_EXACT or key.lower() in _NOISE_EXACT:
        return True
    if _HANDLE.match(key) or _PHOTO_BY.match(key):
        return True
    if _NOISE_LINE.match(line) or _NOISE_LINE.match(key):
        return True
    if _INLINE_COMMERCE.match(line) or _INLINE_COMMERCE.match(key):
        return True
    if _CTA_PREFIX.match(key) or _CTA_PREFIX.match(line):
        return True
    if mega_menu_hits(line) >= 4:
        return True
    if _SITE_TAIL.search(line) or _TOC_HEAD.match(key):
        return True
    if line.endswith("?") and len(line) <= 72:
        return True
    return False


def _looks_like_body(line: str) -> bool:
    if _CTA_PREFIX.match(line) or mega_menu_hits(line) >= 4:
        return False
    if len(line) >= 56 and bool(_BODY_START.search(line)):
        return True
    return len(line) >= 80


def _is_short_productish(line: str) -> bool:
    if _looks_like_body(line):
        return False
    if len(line) > 72 or _BODY_START.search(line):
        return False
    return True


def _drop_leading_recirc(lines: List[str]) -> List[str]:
    for i, line in enumerate(lines):
        if _looks_like_body(line):
            return lines[i:]
    return lines


def _drop_inline_product_stacks(lines: List[str]) -> List[str]:
    """Drop mid-article product-card runs (short lines anchored by price/wishlist)."""
    n = len(lines)
    drop = [False] * n
    i = 0
    while i < n:
        key = _match_key(lines[i])
        if _is_inline_commerce(lines[i], key) or _is_short_productish(lines[i]):
            j = i
            has_commerce = False
            while j < n:
                k = _match_key(lines[j])
                if not (
                    _is_inline_commerce(lines[j], k) or _is_short_productish(lines[j])
                ):
                    break
                if _is_inline_commerce(lines[j], k):
                    has_commerce = True
                j += 1
            if has_commerce and (j - i) >= 2:
                for idx in range(i, j):
                    drop[idx] = True
            i = j
            continue
        i += 1
    return [ln for ln, d in zip(lines, drop) if not d]


def commerce_line_hits(text: str) -> int:
    """Count inline commerce chrome lines (for JSON-LD vs DOM preference)."""
    hits = 0
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        key = _match_key(line)
        if _is_chrome_line(line, key) and (
            _is_inline_commerce(line, key)
            or "wishlist" in key.lower()
            or "jump to review" in key.lower()
            or "$" in line
        ):
            hits += 1
    return hits


def clean_extracted_text(text: str) -> str:
    # Keep product-card chrome through stack drop, then strip remaining chrome.
    provisional: List[str] = []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        key = _match_key(line)
        if not key or _ONLY_WRAP.match(line):
            continue
        if _CUTOFF.match(key):
            if provisional:
                break
            continue
        if _CTA_PREFIX.match(key) or _CTA_PREFIX.match(line):
            if provisional:
                break
            continue
        if _TAG_RESIDUE.search(line):
            continue
        provisional.append(line)
    provisional = _drop_inline_product_stacks(provisional)
    lines = [
        ln
        for ln in provisional
        if not _is_chrome_line(ln, _match_key(ln))
    ]
    lines = _drop_leading_recirc(lines)
    return drop_leading_staff_bios("\n\n".join(lines))[:5000]


def looks_like_chrome_body(text: str) -> bool:
    """True when display text is still nav/CTA shell after clean."""
    from app.utils.article_extract_quality import text_quality

    return bool(text_quality(text).get("is_shell"))


def apply_display_clean_to_topic(topic: dict) -> None:
    """Filter shopping/share chrome in-memory. Prefer content_clean for display."""
    if not isinstance(topic, dict):
        return
    sources = topic.get("sources") or []
    if sources and isinstance(sources[0], dict):
        raw = sources[0].get("content_clean") or sources[0].get("original_content")
        if isinstance(raw, str) and raw.strip():
            cleaned = clean_extracted_text(raw)
            sources[0]["content_clean"] = cleaned
            sources[0]["original_content"] = cleaned
    ts = topic.get("translated_source_content")
    if isinstance(ts, str) and ts.strip():
        topic["translated_source_content"] = clean_extracted_text(ts)
    i18n = topic.get("source_content_i18n")
    if isinstance(i18n, dict):
        cleaned = {}
        for lang, val in i18n.items():
            if isinstance(val, str) and val.strip():
                cleaned[lang] = clean_extracted_text(val)
            else:
                cleaned[lang] = val
        topic["source_content_i18n"] = cleaned
