from datetime import datetime, timezone

from product_intel.clustering import SignalCluster
from product_intel.collectors.manual_sources import build_validation_links
from product_intel.models import (
    KeywordConfig,
    RawSignal,
    ValidationSource,
)
from product_intel.scoring import score_cluster


def signal(title: str, body: str = "", score: int = 12, comments: int = 6) -> RawSignal:
    return RawSignal(
        source_platform="reddit",
        source_community="CleaningTips",
        source_url="https://reddit.example/post",
        title=title,
        body=body,
        created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
        score=score,
        comments_count=comments,
        category_key="home",
    )


def test_score_cluster_marks_visual_low_risk_signal_for_deep_dive():
    keywords = KeywordConfig(
        demand=["looking for"],
        content_breakout=["compact", "easy to clean"],
        risk=["medicine"],
        category_terms={"home": ["sink", "organizer"]},
    )
    cluster = SignalCluster(
        product_concept="compact sink organizer",
        signals=[signal("Looking for compact sink organizer", "Need something easy to clean.")],
    )

    opportunity = score_cluster("2026-06-06", "Home / Organization", ["US", "UK"], cluster, keywords)

    assert opportunity.score.content_breakout_score >= 4
    assert opportunity.score.beginner_fit_score >= 4
    assert opportunity.status == "deep_dive"
    assert "compact sink organizer" in opportunity.tiktok_check_keywords


def test_score_cluster_rejects_risky_signal():
    keywords = KeywordConfig(
        demand=["recommend"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["organizer"]},
    )
    cluster = SignalCluster(
        product_concept="medicine organizer",
        signals=[signal("Recommend compact medicine organizer")],
    )

    opportunity = score_cluster("2026-06-06", "Home / Organization", ["US"], cluster, keywords)

    assert opportunity.status == "reject"
    assert opportunity.risk_tags == ["medicine"]


def test_build_validation_links_quotes_query():
    links = build_validation_links(
        "compact sink organizer",
        {
            "amazon": ValidationSource(
                key="amazon",
                label="Amazon",
                search_url="https://example.com/s?k={query}",
            )
        },
    )

    assert links[0].url == "https://example.com/s?k=compact+sink+organizer"
