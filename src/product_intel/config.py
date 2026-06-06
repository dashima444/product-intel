from __future__ import annotations

from collections.abc import Mapping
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

    markets = _string_list(_require(sources, "markets", "markets"), "markets")
    category_values = _mapping(
        _require(sources, "categories", "categories"), "categories"
    )
    reddit_values = _mapping(_require(sources, "reddit", "reddit"), "reddit")
    validation_source_values = _mapping(
        _require(sources, "validation_sources", "validation_sources"),
        "validation_sources",
    )
    keyword_values = {
        "demand": _string_list(
            _require(keywords, "demand", "keywords.demand"), "keywords.demand"
        ),
        "content_breakout": _string_list(
            _require(keywords, "content_breakout", "keywords.content_breakout"),
            "keywords.content_breakout",
        ),
        "risk": _string_list(
            _require(keywords, "risk", "keywords.risk"), "keywords.risk"
        ),
        "category_terms": _mapping(
            _require(keywords, "category_terms", "keywords.category_terms"),
            "keywords.category_terms",
        ),
    }

    categories = {
        key: CategoryConfig(
            key=key,
            label=_string(
                _require(
                    _mapping(value, f"categories.{key}"),
                    "label",
                    f"categories.{key}.label",
                ),
                f"categories.{key}.label",
            ),
            subreddits=_string_list(
                _require(
                    _mapping(value, f"categories.{key}"),
                    "subreddits",
                    f"categories.{key}.subreddits",
                ),
                f"categories.{key}.subreddits",
            ),
        )
        for key, value in category_values.items()
    }
    reddit = RedditConfig(
        user_agent=_string(
            _require(reddit_values, "user_agent", "reddit.user_agent"),
            "reddit.user_agent",
        ),
        limit_per_subreddit=_int(
            _require(
                reddit_values,
                "limit_per_subreddit",
                "reddit.limit_per_subreddit",
            ),
            "reddit.limit_per_subreddit",
        ),
        lookback_hours=_int(
            _require(reddit_values, "lookback_hours", "reddit.lookback_hours"),
            "reddit.lookback_hours",
        ),
    )
    validation_sources = {
        key: ValidationSource(
            key=key,
            label=_string(
                _require(
                    _mapping(value, f"validation_sources.{key}"),
                    "label",
                    f"validation_sources.{key}.label",
                ),
                f"validation_sources.{key}.label",
            ),
            search_url=_string(
                _require(
                    _mapping(value, f"validation_sources.{key}"),
                    "search_url",
                    f"validation_sources.{key}.search_url",
                ),
                f"validation_sources.{key}.search_url",
            ),
        )
        for key, value in validation_source_values.items()
    }
    keyword_config = KeywordConfig(
        demand=keyword_values["demand"],
        content_breakout=keyword_values["content_breakout"],
        risk=keyword_values["risk"],
        category_terms={
            key: _string_list(value, f"keywords.category_terms.{key}")
            for key, value in keyword_values["category_terms"].items()
        },
    )
    return AppConfig(
        markets=markets,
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


def _require(data: Mapping[str, Any], key: str, path: str) -> Any:
    if key not in data:
        raise ConfigError(f"Missing required config value: {path}")
    return data[key]


def _mapping(value: Any, path: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ConfigError(f"Config value must be a mapping: {path}")
    return value


def _string(value: Any, path: str) -> str:
    if not isinstance(value, str):
        raise ConfigError(f"Config value must be a string: {path}")
    return value


def _string_list(value: Any, path: str) -> list[str]:
    if not isinstance(value, list):
        raise ConfigError(f"Config value must be a list of strings: {path}")
    for item in value:
        if not isinstance(item, str):
            raise ConfigError(f"Config value must be a list of strings: {path}")
    return value


def _int(value: Any, path: str) -> int:
    if isinstance(value, bool):
        raise ConfigError(f"Config value must be an integer: {path}")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ConfigError(f"Config value must be an integer: {path}") from exc
