from pathlib import Path

import pytest

from product_intel.config import ConfigError, load_config


def test_load_config_reads_sources_and_keywords(tmp_path: Path):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "sources.yaml").write_text(
        """
markets: [US, CA]
categories:
  home:
    label: Home
    subreddits: [CleaningTips]
reddit:
  user_agent: test-agent
  limit_per_subreddit: 10
  lookback_hours: 48
validation_sources:
  amazon:
    label: Amazon
    search_url: "https://example.com?q={query}"
""",
        encoding="utf-8",
    )
    (config_dir / "keywords.yaml").write_text(
        """
demand: [recommend]
content_breakout: [compact]
risk: [medicine]
category_terms:
  home: [cleaning]
""",
        encoding="utf-8",
    )

    config = load_config(config_dir)

    assert config.markets == ["US", "CA"]
    assert config.categories["home"].subreddits == ["CleaningTips"]
    assert config.keywords.demand == ["recommend"]


def test_load_config_rejects_missing_required_sections(tmp_path: Path):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "sources.yaml").write_text("markets: [US]\n", encoding="utf-8")
    (config_dir / "keywords.yaml").write_text("demand: [recommend]\n", encoding="utf-8")

    with pytest.raises(ConfigError, match="categories"):
        load_config(config_dir)
