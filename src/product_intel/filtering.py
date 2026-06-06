from __future__ import annotations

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
        kept.append(signal)
    return kept


def find_keyword_hits(text: str, keywords: list[str]) -> list[str]:
    lowered = text.lower()
    return [keyword for keyword in keywords if keyword.lower() in lowered]
