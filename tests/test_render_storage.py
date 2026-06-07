import csv
from datetime import datetime, timezone
from pathlib import Path

from product_intel.models import (
    Opportunity,
    OpportunityScore,
    RawSignal,
    ValidationLink,
)
import product_intel.storage as storage
from product_intel.render import render_daily_report
from product_intel.storage import append_trends, replace_trends_for_date


def opportunity(
    status: str = "deep_dive",
    product_concept: str = "compact sink organizer",
    signals: list[RawSignal] | None = None,
    tiktok_check_keywords: list[str] | None = None,
) -> Opportunity:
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
        product_concept=product_concept,
        target_markets=["US", "UK"],
        signals=signals or [signal],
        signal_type="recommendation_request",
        evidence_summary="1 signal from CleaningTips.",
        score=OpportunityScore(5, 3, 1, 5),
        risk_tags=[],
        status=status,
        next_action="Check TikTok manually.",
        tiktok_check_keywords=tiktok_check_keywords or ["compact sink organizer"],
        validation_links=[
            ValidationLink("amazon", "Amazon", "https://example.com/s?k=compact+sink+organizer")
        ],
    )


def test_render_daily_report_renders_only_top_opportunity_details():
    report = render_daily_report(
        "2026-06-06",
        [
            opportunity(
                "deep_dive",
                product_concept="deep dive organizer",
                tiktok_check_keywords=["deep dive tiktok check"],
            ),
            opportunity(
                "observe",
                product_concept="watchlist rack",
                tiktok_check_keywords=["observe tiktok check"],
            ),
            opportunity(
                "reject",
                product_concept="rejected shelf",
                tiktok_check_keywords=["reject tiktok check"],
            ),
        ],
        failed_sources=["Product Hunt"],
    )

    assert "# Daily Product Intelligence - 2026-06-06" in report
    assert "## Top Opportunities" in report
    assert "## Watchlist" in report
    assert "## Rejected Signals" in report
    assert "Product Hunt" in report
    assert "### 1. deep dive organizer" in report
    assert "watchlist rack" not in report
    assert "rejected shelf" not in report
    assert "deep dive tiktok check" in report
    assert "observe tiktok check" not in report
    assert "reject tiktok check" not in report
    assert "1 watchlist item stored in CSV." in report
    assert "1 rejected signal stored in CSV." in report


def test_append_trends_writes_header_once(tmp_path: Path):
    csv_path = tmp_path / "opportunity-trends.csv"

    append_trends(csv_path, [opportunity("deep_dive")])
    append_trends(csv_path, [opportunity("observe")])

    lines = csv_path.read_text(encoding="utf-8").splitlines()

    assert lines[0].startswith("date,category,product_concept")
    assert len(lines) == 3
    assert "compact sink organizer" in lines[1]


def test_append_trends_writes_header_to_existing_empty_csv(tmp_path: Path):
    csv_path = tmp_path / "opportunity-trends.csv"
    csv_path.touch()

    append_trends(csv_path, [opportunity("deep_dive")])

    lines = csv_path.read_text(encoding="utf-8").splitlines()

    assert lines[0].startswith("date,category,product_concept")
    assert len(lines) == 2


def test_append_trends_preserves_multi_signal_sources(tmp_path: Path):
    csv_path = tmp_path / "opportunity-trends.csv"
    signals = [
        RawSignal(
            source_platform="reddit",
            source_community="CleaningTips",
            source_url="https://reddit.example/post",
            title="Looking for compact sink organizer",
            body="Need something easy to clean.",
            created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
            score=10,
            comments_count=5,
            category_key="home",
        ),
        RawSignal(
            source_platform="reddit",
            source_community="HomeImprovement",
            source_url="https://reddit.example/post-two",
            title="Best under-sink storage",
            body="Trying to reduce clutter.",
            created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
            score=8,
            comments_count=4,
            category_key="home",
        ),
    ]

    append_trends(csv_path, [opportunity("deep_dive", signals=signals)])

    rows = csv_path.read_text(encoding="utf-8").splitlines()

    assert "CleaningTips|HomeImprovement" in rows[1]
    assert "https://reddit.example/post|https://reddit.example/post-two" in rows[1]


def test_replace_trends_for_date_preserves_other_dates(tmp_path: Path):
    csv_path = tmp_path / "opportunity-trends.csv"
    old_date = opportunity("deep_dive")
    old_date.date = "2026-06-05"
    same_date = opportunity("observe")

    append_trends(csv_path, [old_date, same_date])
    replacement = opportunity("deep_dive", product_concept="replacement sink rack")

    replace_trends_for_date(csv_path, "2026-06-06", [replacement])

    rows = csv_path.read_text(encoding="utf-8").splitlines()

    assert len(rows) == 3
    assert "2026-06-05" in rows[1]
    assert "compact sink organizer" in rows[1]
    assert "replacement sink rack" in rows[2]
    assert "2026-06-06,Home / Organization,compact sink organizer" not in "\n".join(rows)


def test_upsert_trends_for_date_preserves_same_date_rows_when_empty(tmp_path: Path):
    csv_path = tmp_path / "opportunity-trends.csv"
    append_trends(csv_path, [opportunity("deep_dive")])

    storage.upsert_trends_for_date(csv_path, "2026-06-06", [])

    rows = list(csv.DictReader(csv_path.read_text(encoding="utf-8").splitlines()))

    assert len(rows) == 1
    assert rows[0]["product_concept"] == "compact sink organizer"


def test_upsert_trends_for_date_replaces_matching_opportunity_when_status_changes(tmp_path: Path):
    csv_path = tmp_path / "opportunity-trends.csv"
    append_trends(csv_path, [opportunity("observe", tiktok_check_keywords=["old keyword"])])

    storage.upsert_trends_for_date(
        csv_path,
        "2026-06-06",
        [opportunity("deep_dive", tiktok_check_keywords=["new keyword"])],
    )

    rows = list(csv.DictReader(csv_path.read_text(encoding="utf-8").splitlines()))

    assert len(rows) == 1
    assert rows[0]["status"] == "deep_dive"
    assert rows[0]["tiktok_check_keywords"] == "new keyword"
