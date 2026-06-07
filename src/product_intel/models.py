from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

OpportunityStatus = Literal["observe", "deep_dive", "reject", "sample_candidate"]


@dataclass(frozen=True)
class CategoryConfig:
    key: str
    label: str
    subreddits: list[str]


@dataclass(frozen=True)
class RedditConfig:
    user_agent: str
    limit_per_subreddit: int
    lookback_hours: int


@dataclass(frozen=True)
class ValidationSource:
    key: str
    label: str
    search_url: str


@dataclass(frozen=True)
class KeywordConfig:
    demand: list[str]
    content_breakout: list[str]
    risk: list[str]
    category_terms: dict[str, list[str]]


@dataclass(frozen=True)
class AppConfig:
    markets: list[str]
    categories: dict[str, CategoryConfig]
    reddit: RedditConfig
    validation_sources: dict[str, ValidationSource]
    keywords: KeywordConfig


@dataclass(frozen=True)
class RawSignal:
    source_platform: str
    source_community: str
    source_url: str
    title: str
    body: str
    created_at: datetime
    score: int
    comments_count: int
    category_key: str

    @property
    def text(self) -> str:
        return f"{self.title}\n{self.body}".strip()


@dataclass(frozen=True)
class OpportunityScore:
    content_breakout_score: int
    sales_validation_score: int
    competition_crowding_score: int
    beginner_fit_score: int


@dataclass(frozen=True)
class ValidationLink:
    source_key: str
    label: str
    url: str


@dataclass
class Opportunity:
    date: str
    category: str
    product_concept: str
    target_markets: list[str]
    signals: list[RawSignal]
    signal_type: str
    evidence_summary: str
    score: OpportunityScore
    risk_tags: list[str]
    status: OpportunityStatus
    next_action: str
    tiktok_check_keywords: list[str]
    validation_links: list[ValidationLink] = field(default_factory=list)
