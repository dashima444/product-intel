from datetime import timezone
from pathlib import Path

from product_intel.collectors.manual_file import ManualFileCollector
from product_intel.models import CategoryConfig


def category(key: str = "home") -> CategoryConfig:
    return CategoryConfig(
        key=key,
        label="Home / Organization",
        subreddits=[],
    )


def test_manual_file_collector_returns_no_signals_when_file_missing(tmp_path: Path):
    collector = ManualFileCollector(tmp_path)

    signals = collector.collect_category(category())

    assert signals == []
    assert collector.failures == []


def test_manual_file_collector_maps_matching_rows_to_raw_signals(tmp_path: Path):
    manual_csv = tmp_path / "data" / "manual-signals.csv"
    manual_csv.parent.mkdir()
    manual_csv.write_text(
        "\n".join(
            [
                "category_key,source_platform,source_community,source_url,title,body,score,comments_count,created_at",
                "home,YouTube,yt-search,https://youtube.example/v1,Looking for compact sink organizer,Need something easy to clean,14,7,2026-06-07T08:30:00+00:00",
                "travel_outdoor_edc,Kickstarter,discover,https://kickstarter.example/p1,Looking for compact toiletry pouch,Travel pouch discussion,12,3,2026-06-07T09:00:00+00:00",
            ]
        ),
        encoding="utf-8",
    )
    collector = ManualFileCollector(tmp_path)

    signals = collector.collect_category(category("home"))

    assert len(signals) == 1
    assert signals[0].source_platform == "YouTube"
    assert signals[0].source_community == "yt-search"
    assert signals[0].source_url == "https://youtube.example/v1"
    assert signals[0].title == "Looking for compact sink organizer"
    assert signals[0].body == "Need something easy to clean"
    assert signals[0].score == 14
    assert signals[0].comments_count == 7
    assert signals[0].created_at.tzinfo == timezone.utc
    assert signals[0].category_key == "home"


def test_manual_file_collector_records_bad_rows_and_continues(tmp_path: Path):
    manual_csv = tmp_path / "data" / "manual-signals.csv"
    manual_csv.parent.mkdir()
    manual_csv.write_text(
        "\n".join(
            [
                "category_key,source_platform,source_community,source_url,title,body,score,comments_count,created_at",
                "home,YouTube,yt-search,,Missing URL,Need compact organizer,14,7,2026-06-07T08:30:00+00:00",
                "home,Product Hunt,launches,https://producthunt.example/p1,Looking for compact sink organizer,Need something easy to clean,bad,7,2026-06-07T08:30:00+00:00",
            ]
        ),
        encoding="utf-8",
    )
    collector = ManualFileCollector(tmp_path)

    signals = collector.collect_category(category("home"))

    assert len(signals) == 1
    assert signals[0].source_platform == "Product Hunt"
    assert signals[0].score == 0
    assert collector.failures == ["Manual signals row 2: source_url is required."]
