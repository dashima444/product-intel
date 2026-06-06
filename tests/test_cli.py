from datetime import datetime, timezone
from pathlib import Path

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


def write_config(root: Path):
    config_dir = root / "config"
    config_dir.mkdir()
    (config_dir / "sources.yaml").write_text(
        """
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
    search_url: "https://example.com/s?k={query}"
  tiktok:
    label: TikTok manual check
    search_url: "https://tiktok.example/search?q={query}"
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
