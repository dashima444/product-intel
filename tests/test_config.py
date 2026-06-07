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
    assert config.reddit.user_agent == "test-agent"
    assert config.reddit.limit_per_subreddit == 10
    assert config.reddit.lookback_hours == 48
    assert config.categories["home"].label == "Home"
    assert config.categories["home"].subreddits == ["CleaningTips"]
    assert config.validation_sources["amazon"].label == "Amazon"
    assert (
        config.validation_sources["amazon"].search_url
        == "https://example.com?q={query}"
    )
    assert config.keywords.demand == ["recommend"]
    assert config.keywords.content_breakout == ["compact"]
    assert config.keywords.risk == ["medicine"]
    assert config.keywords.category_terms["home"] == ["cleaning"]


def test_load_config_rejects_missing_required_sections(tmp_path: Path):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "sources.yaml").write_text("markets: [US]\n", encoding="utf-8")
    (config_dir / "keywords.yaml").write_text("demand: [recommend]\n", encoding="utf-8")

    with pytest.raises(ConfigError, match="categories"):
        load_config(config_dir)


def test_load_config_rejects_scalar_markets(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        sources_overrides={"markets": "US"},
    )

    with pytest.raises(ConfigError, match="markets"):
        load_config(config_dir)


def test_load_config_rejects_scalar_category_subreddits(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        sources_overrides={
            "categories": {
                "home": {"label": "Home", "subreddits": "CleaningTips"}
            }
        },
    )

    with pytest.raises(ConfigError, match="categories.home.subreddits"):
        load_config(config_dir)


def test_load_config_rejects_missing_category_label(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        sources_overrides={"categories": {"home": {"subreddits": ["CleaningTips"]}}},
    )

    with pytest.raises(ConfigError, match="categories.home.label"):
        load_config(config_dir)


def test_load_config_rejects_non_numeric_reddit_limit(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        sources_overrides={
            "reddit": {
                "user_agent": "test-agent",
                "limit_per_subreddit": "many",
                "lookback_hours": 48,
            }
        },
    )

    with pytest.raises(ConfigError, match="reddit.limit_per_subreddit"):
        load_config(config_dir)


def test_load_config_rejects_float_reddit_limit(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        sources_overrides={
            "reddit": {
                "user_agent": "test-agent",
                "limit_per_subreddit": 10.9,
                "lookback_hours": 48,
            }
        },
    )

    with pytest.raises(ConfigError, match="reddit.limit_per_subreddit"):
        load_config(config_dir)


def test_load_config_rejects_boolean_reddit_lookback_hours(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        sources_overrides={
            "reddit": {
                "user_agent": "test-agent",
                "limit_per_subreddit": 10,
                "lookback_hours": True,
            }
        },
    )

    with pytest.raises(ConfigError, match="reddit.lookback_hours"):
        load_config(config_dir)


def test_load_config_rejects_malformed_validation_source_search_url(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        sources_overrides={"validation_sources": {"amazon": {"label": "Amazon"}}},
    )

    with pytest.raises(ConfigError, match="validation_sources.amazon.search_url"):
        load_config(config_dir)


def test_load_config_rejects_scalar_keyword_list(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        keywords_overrides={"demand": "recommend"},
    )

    with pytest.raises(ConfigError, match="keywords.demand"):
        load_config(config_dir)


def test_load_config_rejects_scalar_category_terms(tmp_path: Path):
    config_dir = _write_config(
        tmp_path,
        keywords_overrides={"category_terms": {"home": "cleaning"}},
    )

    with pytest.raises(ConfigError, match="keywords.category_terms.home"):
        load_config(config_dir)


def _write_config(
    tmp_path: Path,
    *,
    sources_overrides: dict | None = None,
    keywords_overrides: dict | None = None,
) -> Path:
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    sources = {
        "markets": ["US", "CA"],
        "categories": {
            "home": {
                "label": "Home",
                "subreddits": ["CleaningTips"],
            }
        },
        "reddit": {
            "user_agent": "test-agent",
            "limit_per_subreddit": 10,
            "lookback_hours": 48,
        },
        "validation_sources": {
            "amazon": {
                "label": "Amazon",
                "search_url": "https://example.com?q={query}",
            }
        },
    }
    keywords = {
        "demand": ["recommend"],
        "content_breakout": ["compact"],
        "risk": ["medicine"],
        "category_terms": {"home": ["cleaning"]},
    }
    if sources_overrides:
        sources.update(sources_overrides)
    if keywords_overrides:
        keywords.update(keywords_overrides)
    (config_dir / "sources.yaml").write_text(_dump_yaml(sources), encoding="utf-8")
    (config_dir / "keywords.yaml").write_text(_dump_yaml(keywords), encoding="utf-8")
    return config_dir


def _dump_yaml(value: dict) -> str:
    import yaml

    return yaml.safe_dump(value)
