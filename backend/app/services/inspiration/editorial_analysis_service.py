"""P3: DeepSeek JSON editorial analysis (separate from summary_flash / Gen po)."""
from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from app.config import settings
from app.services.inspiration.editorial_schema import (
    SECTION_KEYS,
    adversarial_verify,
    parse_editorial_json,
)
from app.services.inspiration.trend_evidence import has_usable_trend_evidence
from app.utils.logger import log_cost_event

logger = logging.getLogger(__name__)

# Bump when prompt/section semantics change (cache must miss old prose).
EDITORIAL_PROMPT_VERSION = "editorial_v3"

_SECTION_HINTS = {
    "brand": (
        "本卡出現的品牌／主體；搜尋／SEO 關注（定性、禁止捏造％）；"
        "客人 Po 這篇如何幫媒體／帳號流量。美食等無品牌時用高搜尋料理名＋符號食材。"
    ),
    "search": "為何系統給這張卡／可驗證關注點（無 Trends 證據勿寫上升％）",
    "audience": "誰該 Po、誰會點／轉；對該觀眾為何值得發這張卡",
    "angle": "建議怎麼 Po（切入點／風險／可複製）；一句扣回「值得發」",
}

_SPECIALIST = {
    "fashion": "時尚美妝專家：重可示範／K-Beauty；少王室時裝週空談",
    "food": "飲食專家：可複製單位＋失敗模式",
    "trend": "科技趨勢專家：產品成熟度＋創作者用法",
    "entertainment": "亞娛專家：人設／信任素材；標自述邊界",
    "finance": "財經專家：事件鏈因果；禁喊單／投資建議",
}


def _prompt(title: str, summary_flash: str, category: str, language: str) -> str:
    lang = language or "zh-TW"
    cat = (category or "").lower()
    specialist = _SPECIALIST.get(cat, "內容策展專家")
    hints = "\n".join(f"- {k}: {_SECTION_HINTS[k]}" for k in SECTION_KEYS)
    return f"""你是網紅內容分析編輯（頻道 Specialist：{specialist}）。只輸出 JSON（不要 markdown）。
語言={lang}；頻道={category}。
核心任務：根據本卡事實，說明「為什麼值得客人去 Po 這張卡的內容」＋專業意見。
禁止泛產業空談、禁止與本卡無關的評論。
每 section 必須含 title、lead（一句導語）、bullets（恰好 3 條；貴精不貴多；主詞+結論+依據）。
title／lead／bullets 全文必須是語言={lang}（專有名詞可保留原文）。
禁止形容詞牆、禁止捏造搜尋％、禁止投資建議口吻。

結構：
{{
  "brand": {{"title":"","lead":"","bullets":["","",""]}},
  "search": {{"title":"","lead":"","bullets":["","",""]}},
  "audience": {{"title":"","lead":"","bullets":["","",""]}},
  "angle": {{"title":"","lead":"","bullets":["","",""]}}
}}

section 含義：
{hints}

標題：{title}
summary_flash（事實錨點）：
{(summary_flash or title)[:500]}
"""


async def generate_editorial_analysis(
    *,
    title: str,
    summary_flash: str,
    category: str,
    language: str = "zh-TW",
    trend_evidence: Optional[Dict[str, Any]] = None,
    topic_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Returns {status, analysis?, reason?} — Gen po must NOT consume this JSON."""
    from app.services.ai.ai_service_factory import AIServiceFactory

    allow_pct = has_usable_trend_evidence(trend_evidence)
    ai = AIServiceFactory.get_service(settings.AI_SERVICE)
    model = getattr(settings, "DEEPSEEK_MODEL_PRO", None) or getattr(
        settings, "DEEPSEEK_MODEL_FLASH", None
    ) or settings.DEEPSEEK_MODEL
    prompt = _prompt(title, summary_flash, category, language)
    last_err = "unknown"
    for _attempt in range(2):
        try:
            raw = (await ai._call_api(prompt, model=model)).strip()
        except Exception as e:
            last_err = f"ai_error:{e}"
            logger.warning("editorial analysis AI fail: %s", e)
            continue
        analysis, reason = parse_editorial_json(raw)
        if not analysis:
            last_err = reason
            continue
        ok, vreason = adversarial_verify(analysis, allow_search_pct=allow_pct)
        if not ok:
            last_err = vreason
            continue
        log_cost_event(
            "EDITORIAL_ANALYSIS_SUCCESS",
            topic_id=topic_id or "pending",
            language=language,
            category=category,
            prompt_version=EDITORIAL_PROMPT_VERSION,
        )
        return {
            "status": "ok",
            "analysis": analysis,
            "language": language,
            "allow_search_pct": allow_pct,
            "prompt_version": EDITORIAL_PROMPT_VERSION,
        }
    return {
        "status": "hold",
        "reason": last_err,
        "language": language,
        "prompt_version": EDITORIAL_PROMPT_VERSION,
    }
