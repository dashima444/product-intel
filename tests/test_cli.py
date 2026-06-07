from datetime import datetime, timezone
from pathlib import Path

import csv
import pytest

from product_intel.cli import run_daily
from product_intel.models import RawSignal


class FakeCollector:
    def collect_category(self, category):
        return [
            RawSignal(
                source_platform="reddit",
                source_community=category.subreddits[0],
                source_url="https://reddit.example/post",
                title="Looking for compact sink organizer",
                body="Need something easy to clean.",
                created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
                score=12,
                comments_count=6,
                category_key=category.key,
            )
        ]


class FailingCollector:
    def collect_category(self, category):
        raise RuntimeError("source unavailable")


def write_config(root: Path, validation_search_url: str = "https://example.com/s?k={query}"):
    config_dir = root / "config"
    config_dir.mkdir()
    (config_dir / "sources.yaml").write_text(
        f"""
markets: [US, UK]
categories:
  home:
    label: Home / Organization
    subreddits: [CleaningTips]
reddit:
  user_agent: test-agent
  limit_per_subreddit: 25
  lookback_hours: 48
validation_sources:
  amazon:
    label: Amazon
    search_url: "{validation_search_url}"
  tiktok:
    label: TikTok manual check
    search_url: "https://tiktok.example/search?q={{query}}"
""",
        encoding="utf-8",
    )
    (config_dir / "keywords.yaml").write_text(
        """
demand: [looking for]
content_breakout: [compact, easy to clean]
risk: [medicine]
category_terms:
  home: [sink, organizer]
""",
        encoding="utf-8",
    )


def test_run_daily_writes_report_and_csv(tmp_path: Path):
    write_config(tmp_path)

    report = run_daily(tmp_path, "2026-06-06", dry_run=False, collector=FakeCollector())

    assert "compact sink organizer" in report
    assert (tmp_path / "reports" / "2026-06-06-daily-product-intel.md").exists()
    assert (tmp_path / "data" / "opportunity-trends.csv").exists()


@pytest.mark.parametrize("date", ["2026/06/06", "2026-02-30"])
def test_run_daily_rejects_invalid_date_before_writing(tmp_path: Path, date: str):
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        run_daily(tmp_path, date, dry_run=False, collector=FakeCollector())

    assert not (tmp_path / "reports").exists()
    assert not (tmp_path / "data").exists()


def test_run_daily_replaces_existing_csv_rows_for_same_date(tmp_path: Path):
    write_config(tmp_path)

    run_daily(tmp_path, "2026-06-06", dry_run=False, collector=FakeCollector())
    run_daily(tmp_path, "2026-06-06", dry_run=False, collector=FakeCollector())

    csv_path = tmp_path / "data" / "opportunity-trends.csv"
    csv_lines = csv_path.read_text(encoding="utf-8").splitlines()
    rows = list(csv.DictReader(csv_lines))

    assert len(csv_lines) == 2
    assert [row["product_concept"] for row in rows] == ["compact sink organizer"]


def test_run_daily_preserves_same_date_csv_rows_when_collection_fails(tmp_path: Path):
    write_config(tmp_path)

    run_daily(tmp_path, "2026-06-06", dry_run=False, collector=FakeCollector())
    report = run_daily(tmp_path, "2026-06-06", dry_run=False, collector=FailingCollector())

    csv_path = tmp_path / "data" / "opportunity-trends.csv"
    rows = list(csv.DictReader(csv_path.read_text(encoding="utf-8").splitlines()))

    assert "source unavailable" in report
    assert len(rows) == 1
    assert rows[0]["product_concept"] == "compact sink organizer"


def test_run_daily_records_validation_link_failure(tmp_path: Path):
    write_config(tmp_path, validation_search_url="https://example.com/s")

    report = run_daily(tmp_path, "2026-06-06", dry_run=False, collector=FakeCollector())

    assert "compact sink organizer" in report
    assert "Validation source amazon search_url must include {query}." in report
    assert (tmp_path / "reports" / "2026-06-06-daily-product-intel.md").exists()
    assert (tmp_path / "data" / "opportunity-trends.csv").exists()


def test_run_daily_uses_manual_signals_when_reddit_fails(tmp_path: Path):
    write_config(tmp_path)
    manual_csv = tmp_path / "data" / "manual-signals.csv"
    manual_csv.parent.mkdir(exist_ok=True)
    manual_csv.write_text(
        "\n".join(
            [
                "category_key,source_platform,source_community,source_url,title,body,score,comments_count,created_at",
                "home,YouTube,yt-search,https://youtube.example/v1,Looking for compact sink organizer,Need something easy to clean,12,6,2026-06-07T08:30:00+00:00",
            ]
        ),
        encoding="utf-8",
    )

    report = run_daily(tmp_path, "2026-06-07", dry_run=False, collector=FailingCollector())

    assert "source unavailable" in report
    assert "compact sink organizer" in report
    rows = list(
        csv.DictReader(
            (tmp_path / "data" / "opportunity-trends.csv")
            .read_text(encoding="utf-8")
            .splitlines()
        )
    )
    assert rows[0]["source_platform"] == "YouTube"
    assert rows[0]["product_concept"] == "compact sink organizer"
