from __future__ import annotations

from product_intel.clustering import SignalCluster
from product_intel.filtering import find_keyword_hits
from product_intel.models import KeywordConfig, Opportunity, OpportunityScore


BEGINNER_POSITIVE_TERMS = [
    "compact",
    "lightweight",
    "portable",
    "organizer",
    "pouch",
    "storage",
    "cleaning",
    "space saving",
    "easy to clean",
]


def score_cluster(
    date: str,
    category_label: str,
    markets: list[str],
    cluster: SignalCluster,
    keywords: KeywordConfig,
) -> Opportunity:
    text = "\n".join(signal.text for signal in cluster.signals)
    risk_hits = find_keyword_hits(text, keywords.risk)
    breakout_hits = find_keyword_hits(text, keywords.content_breakout)
    beginner_hits = find_keyword_hits(text, BEGINNER_POSITIVE_TERMS)

    content_score = _clamp(2 + len(breakout_hits) + min(len(cluster.signals), 2))
    sales_score = _clamp(1 + _engagement_points(cluster))
    crowding_score = 1
    beginner_score = _clamp(2 + len(beginner_hits) - len(risk_hits))

    if risk_hits:
        status = "reject"
        next_action = "Reject for beginner phase because risk terms appear in the signal."
    elif content_score >= 4 and beginner_score >= 4:
        status = "deep_dive"
        next_action = "Check TikTok manually, compare Amazon results, and look for supplier availability."
    else:
        status = "observe"
        next_action = "Keep watching for repeated mentions or stronger validation."

    return Opportunity(
        date=date,
        category=category_label,
        product_concept=cluster.product_concept,
        target_markets=markets,
        signals=cluster.signals,
        signal_type=_infer_signal_type(text),
        evidence_summary=_summarize_evidence(cluster),
        score=OpportunityScore(
            content_breakout_score=content_score,
            sales_validation_score=sales_score,
            competition_crowding_score=crowding_score,
            beginner_fit_score=beginner_score,
        ),
        risk_tags=risk_hits,
        status=status,
        next_action=next_action,
        tiktok_check_keywords=[cluster.product_concept, f"{cluster.product_concept} review"],
    )


def _engagement_points(cluster: SignalCluster) -> int:
    total_score = sum(signal.score for signal in cluster.signals)
    total_comments = sum(signal.comments_count for signal in cluster.signals)
    points = 0
    if total_score >= 10:
        points += 1
    if total_comments >= 5:
        points += 1
    if len(cluster.signals) >= 2:
        points += 1
    return points


def _infer_signal_type(text: str) -> str:
    lowered = text.lower()
    if "alternative" in lowered:
        return "alternative"
    if "recommend" in lowered or "looking for" in lowered:
        return "recommendation_request"
    if "hate" in lowered or "annoying" in lowered or "problem with" in lowered:
        return "complaint"
    return "discussion"


def _summarize_evidence(cluster: SignalCluster) -> str:
    communities = sorted({signal.source_community for signal in cluster.signals})
    return (
        f"{len(cluster.signals)} signal(s) from "
        f"{', '.join(communities)} about {cluster.product_concept}."
    )


def _clamp(value: int) -> int:
    return max(1, min(5, value))
