from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from product_intel.models import (
    AppConfig,
    CategoryConfig,
    KeywordConfig,
    RedditConfig,
    ValidationSource,
)


class ConfigError(ValueError):
    pass


def load_config(config_dir: Path) -> AppConfig:
    sources = _load_yaml(config_dir / "sources.yaml")
    keywords = _load_yaml(config_dir / "keywords.yaml")

    _require(sources, "markets")
    _require(sources, "categories")
    _require(sources, "reddit")
    _require(sources, "validation_sources")
    _require(keywords, "demand")
    _require(keywords, "content_breakout")
    _require(keywords, "risk")
    _require(keywords, "category_terms")

    categories = {
        key: CategoryConfig(
            key=key,
            label=value["label"],
            subreddits=list(value["subreddits"]),
        )
        for key, value in sources["categories"].items()
    }
    reddit = RedditConfig(
        user_agent=sources["reddit"]["user_agent"],
        limit_per_subreddit=int(sources["reddit"]["limit_per_subreddit"]),
        lookback_hours=int(sources["reddit"]["lookback_hours"]),
    )
    validation_sources = {
        key: ValidationSource(
            key=key,
            label=value["label"],
            search_url=value["search_url"],
        )
        for key, value in sources["validation_sources"].items()
    }
    keyword_config = KeywordConfig(
        demand=list(keywords["demand"]),
        content_breakout=list(keywords["content_breakout"]),
        risk=list(keywords["risk"]),
        category_terms={
            key: list(value) for key, value in keywords["category_terms"].items()
        },
    )
    return AppConfig(
        markets=list(sources["markets"]),
        categories=categories,
        reddit=reddit,
        validation_sources=validation_sources,
        keywords=keyword_config,
    )


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ConfigError(f"Missing config file: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ConfigError(f"Config file must contain a mapping: {path}")
    return data


def _require(data: dict[str, Any], key: str) -> None:
    if key not in data:
        raise ConfigError(f"Missing required config section: {key}")
