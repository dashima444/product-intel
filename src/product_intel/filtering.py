from __future__ import annotations

import re

from product_intel.models import KeywordConfig, RawSignal


def filter_signals(signals: list[RawSignal], keywords: KeywordConfig) -> list[RawSignal]:
    kept: list[RawSignal] = []
    for signal in signals:
        text = signal.text
        if find_keyword_hits(text, keywords.risk):
            continue
        if not find_keyword_hits(text, keywords.demand):
            continue
        category_terms = keywords.category_terms.get(signal.category_key, [])
        if category_terms and not find_keyword_hits(text, category_terms):
            continue
        has_content_breakout = bool(find_keyword_hits(text, keywords.content_breakout))
        has_engagement = _has_meaningful_engagement(signal)
        if not has_content_breakout and not has_engagement:
            continue
        kept.append(signal)
    return kept


def find_keyword_hits(text: str, keywords: list[str]) -> list[str]:
    return [
        keyword
        for keyword in keywords
        if re.search(rf"(?<![a-z0-9]){re.escape(keyword)}(?![a-z0-9])", text, re.IGNORECASE)
    ]


def _has_meaningful_engagement(signal: RawSignal) -> bool:
    return signal.score >= 10 or signal.comments_count >= 5
