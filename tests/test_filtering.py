from datetime import datetime, timezone

from product_intel.filtering import filter_signals, find_keyword_hits
from product_intel.models import KeywordConfig, RawSignal


def signal(title: str, body: str = "", category_key: str = "home") -> RawSignal:
    return RawSignal(
        source_platform="reddit",
        source_community="CleaningTips",
        source_url="https://reddit.example/post",
        title=title,
        body=body,
        created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
        score=10,
        comments_count=4,
        category_key=category_key,
    )


def test_find_keyword_hits_is_case_insensitive():
    hits = find_keyword_hits("Looking for a COMPACT sink organizer", ["looking for", "compact"])
    assert hits == ["looking for", "compact"]


def test_filter_signals_keeps_demand_and_category_match():
    keywords = KeywordConfig(
        demand=["looking for"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["sink", "organizer"]},
    )

    kept = filter_signals(
        [signal("Looking for a compact sink organizer"), signal("Movie recommendation")],
        keywords,
    )

    assert [item.title for item in kept] == ["Looking for a compact sink organizer"]


def test_filter_signals_rejects_risk_terms():
    keywords = KeywordConfig(
        demand=["recommend"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["organizer"]},
    )

    kept = filter_signals([signal("Recommend medicine organizer")], keywords)

    assert kept == []
