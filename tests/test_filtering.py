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


def test_find_keyword_hits_uses_word_boundaries():
    assert find_keyword_hits("treatment organizer", ["treat"]) == []


def test_find_keyword_hits_matches_phrases_case_insensitively():
    hits = find_keyword_hits(
        "Looking for EASY TO CLEAN organizer",
        ["looking for", "easy to clean"],
    )

    assert hits == ["looking for", "easy to clean"]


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


def test_filter_signals_rejects_low_quality_signal_without_content_breakout_hit():
    keywords = KeywordConfig(
        demand=["looking for"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["sink", "organizer"]},
    )

    low_quality = signal("Looking for sink organizer")
    low_quality = RawSignal(
        source_platform=low_quality.source_platform,
        source_community=low_quality.source_community,
        source_url=low_quality.source_url,
        title=low_quality.title,
        body=low_quality.body,
        created_at=low_quality.created_at,
        score=9,
        comments_count=4,
        category_key=low_quality.category_key,
    )

    kept = filter_signals([low_quality], keywords)

    assert kept == []


def test_filter_signals_keeps_meaningful_engagement_without_content_breakout_hit():
    keywords = KeywordConfig(
        demand=["looking for"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["sink", "organizer"]},
    )
    score_hit = signal("Looking for sink organizer")
    comments_hit = RawSignal(
        source_platform=score_hit.source_platform,
        source_community=score_hit.source_community,
        source_url=score_hit.source_url,
        title="Looking for sink organizer shelf",
        body=score_hit.body,
        created_at=score_hit.created_at,
        score=9,
        comments_count=5,
        category_key=score_hit.category_key,
    )

    kept = filter_signals([score_hit, comments_hit], keywords)

    assert [item.title for item in kept] == [
        "Looking for sink organizer",
        "Looking for sink organizer shelf",
    ]


def test_filter_signals_rejects_risk_terms():
    keywords = KeywordConfig(
        demand=["recommend"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["organizer"]},
    )

    kept = filter_signals([signal("Recommend medicine organizer")], keywords)

    assert kept == []
