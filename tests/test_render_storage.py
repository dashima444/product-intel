from datetime import datetime, timezone
from pathlib import Path

from product_intel.models import (
    Opportunity,
    OpportunityScore,
    RawSignal,
    ValidationLink,
)
from product_intel.render import render_daily_report
from product_intel.storage import append_trends


def opportunity(status: str = "deep_dive") -> Opportunity:
    signal = RawSignal(
        source_platform="reddit",
        source_community="CleaningTips",
        source_url="https://reddit.example/post",
        title="Looking for compact sink organizer",
        body="Need something easy to clean.",
        created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
        score=10,
        comments_count=5,
        category_key="home",
    )
    return Opportunity(
        date="2026-06-06",
        category="Home / Organization",
        product_concept="compact sink organizer",
        target_markets=["US", "UK"],
        signals=[signal],
        signal_type="recommendation_request",
        evidence_summary="1 signal from CleaningTips.",
        score=OpportunityScore(5, 3, 1, 5),
        risk_tags=[],
        status=status,
        next_action="Check TikTok manually.",
        tiktok_check_keywords=["compact sink organizer"],
        validation_links=[
            ValidationLink("amazon", "Amazon", "https://example.com/s?k=compact+sink+organizer")
        ],
    )


def test_render_daily_report_separates_top_watchlist_and_rejected():
    report = render_daily_report(
        "2026-06-06",
        [opportunity("deep_dive"), opportunity("observe"), opportunity("reject")],
        failed_sources=["Product Hunt"],
    )

    assert "# Daily Product Intelligence - 2026-06-06" in report
    assert "## Top Opportunities" in report
    assert "## Watchlist" in report
    assert "## Rejected Signals" in report
    assert "Product Hunt" in report
    assert "compact sink organizer" in report


def test_append_trends_writes_header_once(tmp_path: Path):
    csv_path = tmp_path / "opportunity-trends.csv"

    append_trends(csv_path, [opportunity("deep_dive")])
    append_trends(csv_path, [opportunity("observe")])

    lines = csv_path.read_text(encoding="utf-8").splitlines()

    assert lines[0].startswith("date,category,product_concept")
    assert len(lines) == 3
    assert "compact sink organizer" in lines[1]
