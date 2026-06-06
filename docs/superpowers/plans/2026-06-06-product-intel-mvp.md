# Product Intel MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local Python CLI that collects beginner-friendly English community product signals, scores them, writes a daily Markdown report, and appends a CSV trend database.

**Architecture:** The MVP is a small Python package with focused modules for configuration, evidence models, source collection, scoring, clustering, rendering, CSV persistence, and CLI orchestration. Reddit is the first automated collector; Amazon, YouTube, Product Hunt, Kickstarter, and TikTok are represented as structured manual-check/search-link enrichment so the user can validate promising concepts without fragile scraping.

**Tech Stack:** Python 3.11+, `requests`, `PyYAML`, `pytest`, local Markdown files, local CSV files.

---

## Scope Check

The approved spec covers one coherent MVP: a local daily intelligence workflow. It includes multiple source types, but only Reddit needs full automated collection in the first implementation because the spec explicitly keeps TikTok manual and treats Amazon/YouTube/Product Hunt/Kickstarter as validation/enrichment sources. This plan keeps the first release small and testable while preserving interfaces for future collectors.

## File Structure

- Create: `pyproject.toml`  
  Declares package metadata, dependencies, pytest configuration, and console script.

- Create: `README.md`  
  Explains setup, daily run command, output files, and current source limitations.

- Create: `config/sources.yaml`  
  Defines observed markets, target categories, subreddits, and validation search sources.

- Create: `config/keywords.yaml`  
  Defines demand, content, risk, and category keywords.

- Create: `config/scoring-rules.md`  
  Human-readable scoring rubric matching the design spec.

- Create: `src/product_intel/__init__.py`  
  Package marker and version.

- Create: `src/product_intel/models.py`  
  Dataclasses and status constants for raw signals, opportunities, scores, and run results.

- Create: `src/product_intel/config.py`  
  Loads YAML configuration and validates required sections.

- Create: `src/product_intel/collectors/reddit.py`  
  Fetches recent public Reddit JSON posts from configured subreddits.

- Create: `src/product_intel/collectors/manual_sources.py`  
  Generates validation search links for Amazon, YouTube, Product Hunt, Kickstarter, and TikTok.

- Create: `src/product_intel/filtering.py`  
  Filters raw signals by category, keyword, risk, and text quality.

- Create: `src/product_intel/clustering.py`  
  Groups similar raw signals into product concepts using simple keyword overlap.

- Create: `src/product_intel/scoring.py`  
  Scores opportunities and assigns `observe`, `deep_dive`, `reject`, or `sample_candidate`.

- Create: `src/product_intel/render.py`  
  Renders the daily Markdown report.

- Create: `src/product_intel/storage.py`  
  Appends opportunities to `data/opportunity-trends.csv` with stable headers.

- Create: `src/product_intel/cli.py`  
  Provides `product-intel run --date YYYY-MM-DD --dry-run`.

- Create: `tests/fixtures/reddit_homeimprovement.json`  
  Small deterministic Reddit response fixture.

- Create: `tests/test_config.py`  
  Verifies config loading and validation.

- Create: `tests/test_filtering.py`  
  Verifies keyword and risk filtering.

- Create: `tests/test_clustering.py`  
  Verifies related signals merge into one opportunity.

- Create: `tests/test_scoring.py`  
  Verifies scoring and statuses.

- Create: `tests/test_render_storage.py`  
  Verifies Markdown and CSV output.

- Create: `tests/test_cli.py`  
  Runs the CLI against mocked collector output.

---

### Task 1: Project Scaffold and Default Config

**Files:**
- Create: `C:/Users/Administrator/product-intel/pyproject.toml`
- Create: `C:/Users/Administrator/product-intel/README.md`
- Create: `C:/Users/Administrator/product-intel/config/sources.yaml`
- Create: `C:/Users/Administrator/product-intel/config/keywords.yaml`
- Create: `C:/Users/Administrator/product-intel/config/scoring-rules.md`
- Create: `C:/Users/Administrator/product-intel/src/product_intel/__init__.py`
- Test: none for this task

- [ ] **Step 1: Add Python project metadata**

Create `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=69", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "product-intel"
version = "0.1.0"
description = "Local daily cross-border ecommerce product intelligence reports"
requires-python = ">=3.11"
dependencies = [
  "PyYAML>=6.0.1",
  "requests>=2.32.0"
]

[project.optional-dependencies]
dev = [
  "pytest>=8.2.0"
]

[project.scripts]
product-intel = "product_intel.cli:main"

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
```

- [ ] **Step 2: Add README**

Create `README.md`:

```markdown
# Product Intel

Local daily product intelligence for beginner cross-border ecommerce research.

The MVP watches English-language demand signals, starts with Reddit automation, and creates:

- `reports/YYYY-MM-DD-daily-product-intel.md`
- `data/opportunity-trends.csv`

## Setup

```powershell
cd C:\Users\Administrator\product-intel
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Run

```powershell
product-intel run --date 2026-06-06
```

Use dry-run mode to print the report without writing files:

```powershell
product-intel run --date 2026-06-06 --dry-run
```

## Source Policy

Reddit is the first automated source. Amazon, YouTube, Product Hunt, Kickstarter, and TikTok are included as manual validation links for each opportunity so the first version stays stable and beginner-friendly.
```

- [ ] **Step 3: Add default source configuration**

Create `config/sources.yaml`:

```yaml
markets:
  - US
  - CA
  - UK
  - AU

categories:
  home:
    label: "Home / Organization / Cleaning"
    subreddits:
      - HomeImprovement
      - CleaningTips
      - organization
      - Declutter
      - DIY
      - BuyItForLife
      - Frugal
  travel_outdoor_edc:
    label: "Travel / Outdoor / EDC"
    subreddits:
      - onebag
      - ManyBaggers
      - CampingGear
      - Ultralight
      - EDC
      - TravelHacks
      - backpacking

reddit:
  user_agent: "product-intel-mvp/0.1 by local-researcher"
  limit_per_subreddit: 25
  lookback_hours: 48

validation_sources:
  amazon:
    label: "Amazon"
    search_url: "https://www.amazon.com/s?k={query}"
  youtube:
    label: "YouTube"
    search_url: "https://www.youtube.com/results?search_query={query}"
  product_hunt:
    label: "Product Hunt"
    search_url: "https://www.producthunt.com/search?q={query}"
  kickstarter:
    label: "Kickstarter"
    search_url: "https://www.kickstarter.com/discover/advanced?term={query}"
  tiktok:
    label: "TikTok manual check"
    search_url: "https://www.tiktok.com/search?q={query}"
```

- [ ] **Step 4: Add keyword configuration**

Create `config/keywords.yaml`:

```yaml
demand:
  - looking for
  - recommend
  - recommendation
  - alternative
  - worth it
  - annoying
  - hate
  - problem with
  - best way to
  - need help
  - compact
  - lightweight
  - easy to clean
  - space saving

content_breakout:
  - before and after
  - organizer
  - foldable
  - compact
  - portable
  - lightweight
  - easy to clean
  - quick setup
  - travel size
  - declutter

risk:
  - medicine
  - medical
  - cure
  - treat
  - supplement
  - baby safety
  - car seat
  - copyrighted
  - trademark
  - replica
  - fragile
  - battery

category_terms:
  home:
    - cleaning
    - storage
    - organizer
    - sink
    - kitchen
    - closet
    - declutter
    - space saving
    - laundry
  travel_outdoor_edc:
    - backpack
    - pouch
    - packing
    - camping
    - hiking
    - ultralight
    - edc
    - travel
    - compact
    - portable
```

- [ ] **Step 5: Add scoring rules document**

Create `config/scoring-rules.md`:

```markdown
# Scoring Rules

All scores are 1-5.

## Content Breakout Score

Score high when a product concept is visual, easy to demonstrate, solves a visible annoyance, or supports before-and-after content.

## Sales Validation Score

Score high when related products show purchase intent through Amazon search results, reviews, YouTube comments, Product Hunt activity, or Kickstarter backing.

## Competition Crowding Score

Higher means more dangerous. Score high when search results show many identical products, severe price competition, or mature competitors with many reviews.

## Beginner Fit Score

Score high when the product is small, lightweight, low-regulation, low-IP-risk, easy to ship, and possible to differentiate through bundles, colors, sizes, scenes, packaging, or instructions.
```

- [ ] **Step 6: Add package marker**

Create `src/product_intel/__init__.py`:

```python
__version__ = "0.1.0"
```

- [ ] **Step 7: Commit scaffold**

Run:

```powershell
git add pyproject.toml README.md config src/product_intel/__init__.py
git commit -m "chore: scaffold product intel project"
```

Expected: commit succeeds with the created files.

---

### Task 2: Models and Configuration Loader

**Files:**
- Create: `C:/Users/Administrator/product-intel/src/product_intel/models.py`
- Create: `C:/Users/Administrator/product-intel/src/product_intel/config.py`
- Create: `C:/Users/Administrator/product-intel/tests/test_config.py`

- [ ] **Step 1: Write failing config tests**

Create `tests/test_config.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
pytest tests/test_config.py -v
```

Expected: FAIL because `product_intel.config` does not exist.

- [ ] **Step 3: Implement models**

Create `src/product_intel/models.py`:

```python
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
```

- [ ] **Step 4: Implement config loader**

Create `src/product_intel/config.py`:

```python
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
```

- [ ] **Step 5: Run config tests**

Run:

```powershell
pytest tests/test_config.py -v
```

Expected: PASS.

- [ ] **Step 6: Commit models and config**

Run:

```powershell
git add src/product_intel/models.py src/product_intel/config.py tests/test_config.py
git commit -m "feat: add config loading"
```

Expected: commit succeeds.

---

### Task 3: Filtering and Clustering

**Files:**
- Create: `C:/Users/Administrator/product-intel/src/product_intel/filtering.py`
- Create: `C:/Users/Administrator/product-intel/src/product_intel/clustering.py`
- Create: `C:/Users/Administrator/product-intel/tests/test_filtering.py`
- Create: `C:/Users/Administrator/product-intel/tests/test_clustering.py`

- [ ] **Step 1: Write failing filtering tests**

Create `tests/test_filtering.py`:

```python
from datetime import datetime, timezone

from product_intel.filtering import filter_signals, find_keyword_hits
from product_intel.models import KeywordConfig, RawSignal


def signal(title: str, body: str = "", category_key: str = "home") -> RawSignal:
    return RawSignal(
        source_platform="reddit",
        source_community="CleaningTips",
        source_url="https://reddit.example/post",
        title=title,
        body=body,
        created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
        score=10,
        comments_count=4,
        category_key=category_key,
    )


def test_find_keyword_hits_is_case_insensitive():
    hits = find_keyword_hits("Looking for a COMPACT sink organizer", ["looking for", "compact"])
    assert hits == ["looking for", "compact"]


def test_filter_signals_keeps_demand_and_category_match():
    keywords = KeywordConfig(
        demand=["looking for"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["sink", "organizer"]},
    )

    kept = filter_signals(
        [signal("Looking for a compact sink organizer"), signal("Movie recommendation")],
        keywords,
    )

    assert [item.title for item in kept] == ["Looking for a compact sink organizer"]


def test_filter_signals_rejects_risk_terms():
    keywords = KeywordConfig(
        demand=["recommend"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["organizer"]},
    )

    kept = filter_signals([signal("Recommend medicine organizer")], keywords)

    assert kept == []
```

- [ ] **Step 2: Write failing clustering tests**

Create `tests/test_clustering.py`:

```python
from datetime import datetime, timezone

from product_intel.clustering import cluster_signals
from product_intel.models import RawSignal


def signal(title: str, community: str = "onebag") -> RawSignal:
    return RawSignal(
        source_platform="reddit",
        source_community=community,
        source_url=f"https://reddit.example/{title.replace(' ', '-')}",
        title=title,
        body="",
        created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
        score=5,
        comments_count=2,
        category_key="travel_outdoor_edc",
    )


def test_cluster_signals_groups_similar_product_concepts():
    clusters = cluster_signals(
        [
            signal("Looking for compact toiletry pouch"),
            signal("Recommend lightweight toiletry pouch for onebag"),
            signal("Best camping mug"),
        ]
    )

    concepts = sorted(cluster.product_concept for cluster in clusters)

    assert concepts == ["camping mug", "compact toiletry pouch"]
    assert len(clusters[1].signals) >= 1
```

- [ ] **Step 3: Run tests to verify failure**

Run:

```powershell
pytest tests/test_filtering.py tests/test_clustering.py -v
```

Expected: FAIL because `filtering.py` and `clustering.py` do not exist.

- [ ] **Step 4: Implement filtering**

Create `src/product_intel/filtering.py`:

```python
from __future__ import annotations

from product_intel.models import KeywordConfig, RawSignal


def filter_signals(signals: list[RawSignal], keywords: KeywordConfig) -> list[RawSignal]:
    kept: list[RawSignal] = []
    for signal in signals:
        text = signal.text
        if find_keyword_hits(text, keywords.risk):
            continue
        if not find_keyword_hits(text, keywords.demand):
            continue
        category_terms = keywords.category_terms.get(signal.category_key, [])
        if category_terms and not find_keyword_hits(text, category_terms):
            continue
        kept.append(signal)
    return kept


def find_keyword_hits(text: str, keywords: list[str]) -> list[str]:
    lowered = text.lower()
    return [keyword for keyword in keywords if keyword.lower() in lowered]
```

- [ ] **Step 5: Implement clustering**

Create `src/product_intel/clustering.py`:

```python
from __future__ import annotations

from dataclasses import dataclass
import re

from product_intel.models import RawSignal

STOPWORDS = {
    "a",
    "an",
    "and",
    "any",
    "best",
    "for",
    "good",
    "looking",
    "need",
    "recommend",
    "recommendation",
    "the",
    "to",
    "with",
}


@dataclass
class SignalCluster:
    product_concept: str
    signals: list[RawSignal]


def cluster_signals(signals: list[RawSignal]) -> list[SignalCluster]:
    clusters: list[SignalCluster] = []
    for signal in signals:
        concept = _extract_concept(signal.title)
        existing = _find_similar_cluster(concept, clusters)
        if existing is None:
            clusters.append(SignalCluster(product_concept=concept, signals=[signal]))
        else:
            existing.signals.append(signal)
    return clusters


def _find_similar_cluster(concept: str, clusters: list[SignalCluster]) -> SignalCluster | None:
    concept_tokens = set(concept.split())
    for cluster in clusters:
        cluster_tokens = set(cluster.product_concept.split())
        if concept_tokens & cluster_tokens and len(concept_tokens & cluster_tokens) >= 2:
            return cluster
    return None


def _extract_concept(title: str) -> str:
    tokens = [
        token
        for token in re.findall(r"[a-z0-9]+", title.lower())
        if token not in STOPWORDS and len(token) > 2
    ]
    if not tokens:
        return title.lower().strip()
    return " ".join(tokens[-3:]) if len(tokens) >= 3 else " ".join(tokens)
```

- [ ] **Step 6: Run filtering and clustering tests**

Run:

```powershell
pytest tests/test_filtering.py tests/test_clustering.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit filtering and clustering**

Run:

```powershell
git add src/product_intel/filtering.py src/product_intel/clustering.py tests/test_filtering.py tests/test_clustering.py
git commit -m "feat: filter and cluster product signals"
```

Expected: commit succeeds.

---

### Task 4: Scoring and Manual Validation Links

**Files:**
- Create: `C:/Users/Administrator/product-intel/src/product_intel/scoring.py`
- Create: `C:/Users/Administrator/product-intel/src/product_intel/collectors/manual_sources.py`
- Create: `C:/Users/Administrator/product-intel/src/product_intel/collectors/__init__.py`
- Create: `C:/Users/Administrator/product-intel/tests/test_scoring.py`

- [ ] **Step 1: Write failing scoring tests**

Create `tests/test_scoring.py`:

```python
from datetime import datetime, timezone

from product_intel.clustering import SignalCluster
from product_intel.collectors.manual_sources import build_validation_links
from product_intel.models import (
    KeywordConfig,
    RawSignal,
    ValidationSource,
)
from product_intel.scoring import score_cluster


def signal(title: str, body: str = "", score: int = 12, comments: int = 6) -> RawSignal:
    return RawSignal(
        source_platform="reddit",
        source_community="CleaningTips",
        source_url="https://reddit.example/post",
        title=title,
        body=body,
        created_at=datetime(2026, 6, 6, tzinfo=timezone.utc),
        score=score,
        comments_count=comments,
        category_key="home",
    )


def test_score_cluster_marks_visual_low_risk_signal_for_deep_dive():
    keywords = KeywordConfig(
        demand=["looking for"],
        content_breakout=["compact", "easy to clean"],
        risk=["medicine"],
        category_terms={"home": ["sink", "organizer"]},
    )
    cluster = SignalCluster(
        product_concept="compact sink organizer",
        signals=[signal("Looking for compact sink organizer", "Need something easy to clean.")],
    )

    opportunity = score_cluster("2026-06-06", "Home / Organization", ["US", "UK"], cluster, keywords)

    assert opportunity.score.content_breakout_score >= 4
    assert opportunity.score.beginner_fit_score >= 4
    assert opportunity.status == "deep_dive"
    assert "compact sink organizer" in opportunity.tiktok_check_keywords


def test_score_cluster_rejects_risky_signal():
    keywords = KeywordConfig(
        demand=["recommend"],
        content_breakout=["compact"],
        risk=["medicine"],
        category_terms={"home": ["organizer"]},
    )
    cluster = SignalCluster(
        product_concept="medicine organizer",
        signals=[signal("Recommend compact medicine organizer")],
    )

    opportunity = score_cluster("2026-06-06", "Home / Organization", ["US"], cluster, keywords)

    assert opportunity.status == "reject"
    assert opportunity.risk_tags == ["medicine"]


def test_build_validation_links_quotes_query():
    links = build_validation_links(
        "compact sink organizer",
        {
            "amazon": ValidationSource(
                key="amazon",
                label="Amazon",
                search_url="https://example.com/s?k={query}",
            )
        },
    )

    assert links[0].url == "https://example.com/s?k=compact+sink+organizer"
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
pytest tests/test_scoring.py -v
```

Expected: FAIL because `scoring.py` and `manual_sources.py` do not exist.

- [ ] **Step 3: Add collectors package marker**

Create `src/product_intel/collectors/__init__.py`:

```python
"""Source collectors for product intelligence signals."""
```

- [ ] **Step 4: Implement manual validation links**

Create `src/product_intel/collectors/manual_sources.py`:

```python
from __future__ import annotations

from urllib.parse import quote_plus

from product_intel.models import ValidationLink, ValidationSource


def build_validation_links(
    product_concept: str,
    validation_sources: dict[str, ValidationSource],
) -> list[ValidationLink]:
    query = quote_plus(product_concept)
    return [
        ValidationLink(
            source_key=source.key,
            label=source.label,
            url=source.search_url.format(query=query),
        )
        for source in validation_sources.values()
    ]
```

- [ ] **Step 5: Implement scoring**

Create `src/product_intel/scoring.py`:

```python
from __future__ import annotations

from product_intel.clustering import SignalCluster
from product_intel.filtering import find_keyword_hits
from product_intel.models import KeywordConfig, Opportunity, OpportunityScore


BEGINNER_POSITIVE_TERMS = [
    "compact",
    "lightweight",
    "portable",
    "organizer",
    "pouch",
    "storage",
    "cleaning",
    "space saving",
    "easy to clean",
]


def score_cluster(
    date: str,
    category_label: str,
    markets: list[str],
    cluster: SignalCluster,
    keywords: KeywordConfig,
) -> Opportunity:
    text = "\n".join(signal.text for signal in cluster.signals)
    risk_hits = find_keyword_hits(text, keywords.risk)
    breakout_hits = find_keyword_hits(text, keywords.content_breakout)
    beginner_hits = find_keyword_hits(text, BEGINNER_POSITIVE_TERMS)

    content_score = _clamp(2 + len(breakout_hits) + min(len(cluster.signals), 2))
    sales_score = _clamp(1 + _engagement_points(cluster))
    crowding_score = 1
    beginner_score = _clamp(2 + len(beginner_hits) - len(risk_hits))

    if risk_hits:
        status = "reject"
        next_action = "Reject for beginner phase because risk terms appear in the signal."
    elif content_score >= 4 and beginner_score >= 4:
        status = "deep_dive"
        next_action = "Check TikTok manually, compare Amazon results, and look for supplier availability."
    else:
        status = "observe"
        next_action = "Keep watching for repeated mentions or stronger validation."

    return Opportunity(
        date=date,
        category=category_label,
        product_concept=cluster.product_concept,
        target_markets=markets,
        signals=cluster.signals,
        signal_type=_infer_signal_type(text),
        evidence_summary=_summarize_evidence(cluster),
        score=OpportunityScore(
            content_breakout_score=content_score,
            sales_validation_score=sales_score,
            competition_crowding_score=crowding_score,
            beginner_fit_score=beginner_score,
        ),
        risk_tags=risk_hits,
        status=status,
        next_action=next_action,
        tiktok_check_keywords=[cluster.product_concept, f"{cluster.product_concept} review"],
    )


def _engagement_points(cluster: SignalCluster) -> int:
    total_score = sum(signal.score for signal in cluster.signals)
    total_comments = sum(signal.comments_count for signal in cluster.signals)
    points = 0
    if total_score >= 10:
        points += 1
    if total_comments >= 5:
        points += 1
    if len(cluster.signals) >= 2:
        points += 1
    return points


def _infer_signal_type(text: str) -> str:
    lowered = text.lower()
    if "alternative" in lowered:
        return "alternative"
    if "recommend" in lowered or "looking for" in lowered:
        return "recommendation_request"
    if "hate" in lowered or "annoying" in lowered or "problem with" in lowered:
        return "complaint"
    return "discussion"


def _summarize_evidence(cluster: SignalCluster) -> str:
    communities = sorted({signal.source_community for signal in cluster.signals})
    return (
        f"{len(cluster.signals)} signal(s) from "
        f"{', '.join(communities)} about {cluster.product_concept}."
    )


def _clamp(value: int) -> int:
    return max(1, min(5, value))
```

- [ ] **Step 6: Run scoring tests**

Run:

```powershell
pytest tests/test_scoring.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit scoring and validation links**

Run:

```powershell
git add src/product_intel/scoring.py src/product_intel/collectors tests/test_scoring.py
git commit -m "feat: score opportunities"
```

Expected: commit succeeds.

---

### Task 5: Reddit Collector

**Files:**
- Create: `C:/Users/Administrator/product-intel/src/product_intel/collectors/reddit.py`
- Create: `C:/Users/Administrator/product-intel/tests/fixtures/reddit_homeimprovement.json`
- Create: `C:/Users/Administrator/product-intel/tests/test_reddit_collector.py`

- [ ] **Step 1: Write Reddit fixture**

Create `tests/fixtures/reddit_homeimprovement.json`:

```json
{
  "data": {
    "children": [
      {
        "data": {
          "title": "Looking for a compact sink-side organizer",
          "selftext": "I need something easy to clean for a tiny kitchen.",
          "created_utc": 1780747200,
          "score": 22,
          "num_comments": 9,
          "permalink": "/r/HomeImprovement/comments/example/compact_sink_organizer/"
        }
      }
    ]
  }
}
```

- [ ] **Step 2: Write failing collector test**

Create `tests/test_reddit_collector.py`:

```python
import json
from pathlib import Path

from product_intel.collectors.reddit import RedditCollector
from product_intel.models import CategoryConfig, RedditConfig


class FakeResponse:
    def __init__(self, payload: dict):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, payload: dict):
        self.payload = payload
        self.calls = []

    def get(self, url, headers, params, timeout):
        self.calls.append((url, headers, params, timeout))
        return FakeResponse(self.payload)


def test_reddit_collector_maps_listing_to_raw_signal():
    payload = json.loads(Path("tests/fixtures/reddit_homeimprovement.json").read_text(encoding="utf-8"))
    session = FakeSession(payload)
    collector = RedditCollector(
        reddit_config=RedditConfig(
            user_agent="test-agent",
            limit_per_subreddit=25,
            lookback_hours=48,
        ),
        session=session,
    )

    signals = collector.collect_category(
        CategoryConfig(
            key="home",
            label="Home",
            subreddits=["HomeImprovement"],
        )
    )

    assert len(signals) == 1
    assert signals[0].title == "Looking for a compact sink-side organizer"
    assert signals[0].source_community == "HomeImprovement"
    assert signals[0].source_url.startswith("https://www.reddit.com/r/HomeImprovement")
    assert session.calls[0][1]["User-Agent"] == "test-agent"
```

- [ ] **Step 3: Run test to verify failure**

Run:

```powershell
pytest tests/test_reddit_collector.py -v
```

Expected: FAIL because `collectors/reddit.py` does not exist.

- [ ] **Step 4: Implement Reddit collector**

Create `src/product_intel/collectors/reddit.py`:

```python
from __future__ import annotations

from datetime import datetime, timezone
from typing import Protocol

import requests

from product_intel.models import CategoryConfig, RawSignal, RedditConfig


class HttpSession(Protocol):
    def get(self, url: str, headers: dict[str, str], params: dict[str, object], timeout: int):
        ...


class RedditCollector:
    def __init__(self, reddit_config: RedditConfig, session: HttpSession | None = None) -> None:
        self.reddit_config = reddit_config
        self.session = session or requests.Session()

    def collect_category(self, category: CategoryConfig) -> list[RawSignal]:
        signals: list[RawSignal] = []
        for subreddit in category.subreddits:
            signals.extend(self._collect_subreddit(category.key, subreddit))
        return signals

    def _collect_subreddit(self, category_key: str, subreddit: str) -> list[RawSignal]:
        url = f"https://www.reddit.com/r/{subreddit}/new.json"
        response = self.session.get(
            url,
            headers={"User-Agent": self.reddit_config.user_agent},
            params={"limit": self.reddit_config.limit_per_subreddit},
            timeout=20,
        )
        response.raise_for_status()
        payload = response.json()
        children = payload.get("data", {}).get("children", [])
        return [
            self._map_post(category_key, subreddit, child.get("data", {}))
            for child in children
            if child.get("data")
        ]

    def _map_post(self, category_key: str, subreddit: str, data: dict) -> RawSignal:
        permalink = data.get("permalink", "")
        created_utc = float(data.get("created_utc", 0))
        return RawSignal(
            source_platform="reddit",
            source_community=subreddit,
            source_url=f"https://www.reddit.com{permalink}",
            title=data.get("title", ""),
            body=data.get("selftext", ""),
            created_at=datetime.fromtimestamp(created_utc, tz=timezone.utc),
            score=int(data.get("score", 0)),
            comments_count=int(data.get("num_comments", 0)),
            category_key=category_key,
        )
```

- [ ] **Step 5: Run collector test**

Run:

```powershell
pytest tests/test_reddit_collector.py -v
```

Expected: PASS.

- [ ] **Step 6: Commit Reddit collector**

Run:

```powershell
git add src/product_intel/collectors/reddit.py tests/fixtures/reddit_homeimprovement.json tests/test_reddit_collector.py
git commit -m "feat: collect reddit signals"
```

Expected: commit succeeds.

---

### Task 6: Report Rendering and CSV Storage

**Files:**
- Create: `C:/Users/Administrator/product-intel/src/product_intel/render.py`
- Create: `C:/Users/Administrator/product-intel/src/product_intel/storage.py`
- Create: `C:/Users/Administrator/product-intel/tests/test_render_storage.py`

- [ ] **Step 1: Write failing render and storage tests**

Create `tests/test_render_storage.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
pytest tests/test_render_storage.py -v
```

Expected: FAIL because `render.py` and `storage.py` do not exist.

- [ ] **Step 3: Implement report rendering**

Create `src/product_intel/render.py`:

```python
from __future__ import annotations

from product_intel.models import Opportunity


def render_daily_report(
    date: str,
    opportunities: list[Opportunity],
    failed_sources: list[str] | None = None,
) -> str:
    failed_sources = failed_sources or []
    top = [item for item in opportunities if item.status in {"deep_dive", "sample_candidate"}]
    watchlist = [item for item in opportunities if item.status == "observe"]
    rejected = [item for item in opportunities if item.status == "reject"]

    lines = [
        f"# Daily Product Intelligence - {date}",
        "",
    ]
    if failed_sources:
        lines.extend(["## Source Failures", "", *[f"- {source}" for source in failed_sources], ""])

    lines.extend(["## Top Opportunities", ""])
    lines.extend(_render_items(top) if top else ["No top opportunities today.", ""])

    lines.extend(["## Watchlist", ""])
    lines.extend(_render_items(watchlist) if watchlist else ["No watchlist items today.", ""])

    lines.extend(["## Rejected Signals", ""])
    lines.extend(_render_items(rejected) if rejected else ["No rejected signals today.", ""])

    keywords = sorted({kw for item in opportunities for kw in item.tiktok_check_keywords})
    lines.extend(["## TikTok Manual Check Keywords", ""])
    lines.extend([f"- {keyword}" for keyword in keywords] if keywords else ["No TikTok checks today."])
    lines.append("")

    lines.extend(["## Tomorrow's Search Focus", ""])
    lines.append(_tomorrow_focus(opportunities))
    lines.append("")
    return "\n".join(lines)


def _render_items(items: list[Opportunity]) -> list[str]:
    lines: list[str] = []
    for index, item in enumerate(items, start=1):
        lines.extend(
            [
                f"### {index}. {item.product_concept}",
                f"- Category: {item.category}",
                f"- Market signal: {', '.join(item.target_markets)}",
                f"- Why it may rise: {item.evidence_summary}",
                f"- Evidence: {_evidence_links(item)}",
                f"- Content breakout score: {item.score.content_breakout_score}",
                f"- Sales validation score: {item.score.sales_validation_score}",
                f"- Competition crowding: {item.score.competition_crowding_score}",
                f"- Beginner fit: {item.score.beginner_fit_score}",
                f"- Risk tags: {', '.join(item.risk_tags) if item.risk_tags else 'none'}",
                f"- Recommended action: {item.next_action}",
                f"- Validation links: {_validation_links(item)}",
                "",
            ]
        )
    return lines


def _evidence_links(item: Opportunity) -> str:
    return "; ".join(f"{signal.source_community}: {signal.source_url}" for signal in item.signals)


def _validation_links(item: Opportunity) -> str:
    if not item.validation_links:
        return "none"
    return "; ".join(f"{link.label}: {link.url}" for link in item.validation_links)


def _tomorrow_focus(opportunities: list[Opportunity]) -> str:
    deep_dive_categories = sorted(
        {item.category for item in opportunities if item.status in {"deep_dive", "sample_candidate"}}
    )
    if deep_dive_categories:
        return f"Re-check: {', '.join(deep_dive_categories)}."
    return "Keep scanning home organization, cleaning tools, travel gear, outdoor gear, and EDC."
```

- [ ] **Step 4: Implement CSV storage**

Create `src/product_intel/storage.py`:

```python
from __future__ import annotations

import csv
from pathlib import Path

from product_intel.models import Opportunity

CSV_FIELDS = [
    "date",
    "category",
    "product_concept",
    "target_markets",
    "source_platform",
    "source_community",
    "source_url",
    "signal_type",
    "evidence_summary",
    "content_breakout_score",
    "sales_validation_score",
    "competition_crowding_score",
    "beginner_fit_score",
    "risk_tags",
    "status",
    "next_action",
    "tiktok_check_keywords",
]


def append_trends(csv_path: Path, opportunities: list[Opportunity]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        if write_header:
            writer.writeheader()
        for item in opportunities:
            writer.writerow(_to_row(item))


def _to_row(item: Opportunity) -> dict[str, object]:
    first_signal = item.signals[0] if item.signals else None
    return {
        "date": item.date,
        "category": item.category,
        "product_concept": item.product_concept,
        "target_markets": "|".join(item.target_markets),
        "source_platform": first_signal.source_platform if first_signal else "",
        "source_community": first_signal.source_community if first_signal else "",
        "source_url": first_signal.source_url if first_signal else "",
        "signal_type": item.signal_type,
        "evidence_summary": item.evidence_summary,
        "content_breakout_score": item.score.content_breakout_score,
        "sales_validation_score": item.score.sales_validation_score,
        "competition_crowding_score": item.score.competition_crowding_score,
        "beginner_fit_score": item.score.beginner_fit_score,
        "risk_tags": "|".join(item.risk_tags),
        "status": item.status,
        "next_action": item.next_action,
        "tiktok_check_keywords": "|".join(item.tiktok_check_keywords),
    }
```

- [ ] **Step 5: Run render and storage tests**

Run:

```powershell
pytest tests/test_render_storage.py -v
```

Expected: PASS.

- [ ] **Step 6: Commit rendering and storage**

Run:

```powershell
git add src/product_intel/render.py src/product_intel/storage.py tests/test_render_storage.py
git commit -m "feat: render reports and persist trends"
```

Expected: commit succeeds.

---

### Task 7: CLI Orchestration

**Files:**
- Create: `C:/Users/Administrator/product-intel/src/product_intel/cli.py`
- Create: `C:/Users/Administrator/product-intel/tests/test_cli.py`

- [ ] **Step 1: Write failing CLI test**

Create `tests/test_cli.py`:

```python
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
```

- [ ] **Step 2: Run CLI test to verify failure**

Run:

```powershell
pytest tests/test_cli.py -v
```

Expected: FAIL because `cli.py` does not exist.

- [ ] **Step 3: Implement CLI**

Create `src/product_intel/cli.py`:

```python
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Protocol

from product_intel.clustering import cluster_signals
from product_intel.collectors.manual_sources import build_validation_links
from product_intel.collectors.reddit import RedditCollector
from product_intel.config import load_config
from product_intel.filtering import filter_signals
from product_intel.models import CategoryConfig, RawSignal
from product_intel.render import render_daily_report
from product_intel.scoring import score_cluster
from product_intel.storage import append_trends


class CategoryCollector(Protocol):
    def collect_category(self, category: CategoryConfig) -> list[RawSignal]:
        ...


def run_daily(
    project_root: Path,
    date: str,
    dry_run: bool,
    collector: CategoryCollector | None = None,
) -> str:
    config = load_config(project_root / "config")
    collector = collector or RedditCollector(config.reddit)
    failed_sources: list[str] = []
    opportunities = []

    for category in config.categories.values():
        try:
            raw_signals = collector.collect_category(category)
        except Exception as exc:
            failed_sources.append(f"Reddit {category.label}: {exc}")
            continue
        filtered = filter_signals(raw_signals, config.keywords)
        for cluster in cluster_signals(filtered):
            opportunity = score_cluster(
                date=date,
                category_label=category.label,
                markets=config.markets,
                cluster=cluster,
                keywords=config.keywords,
            )
            opportunity.validation_links = build_validation_links(
                opportunity.product_concept,
                config.validation_sources,
            )
            opportunities.append(opportunity)

    report = render_daily_report(date, opportunities, failed_sources=failed_sources)
    if not dry_run:
        reports_dir = project_root / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        (reports_dir / f"{date}-daily-product-intel.md").write_text(report, encoding="utf-8")
        append_trends(project_root / "data" / "opportunity-trends.csv", opportunities)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(prog="product-intel")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--date", required=True)
    run_parser.add_argument("--project-root", default=".")
    run_parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.command == "run":
        report = run_daily(
            project_root=Path(args.project_root).resolve(),
            date=args.date,
            dry_run=args.dry_run,
        )
        print(report)
```

- [ ] **Step 4: Run CLI test**

Run:

```powershell
pytest tests/test_cli.py -v
```

Expected: PASS.

- [ ] **Step 5: Run all tests**

Run:

```powershell
pytest -v
```

Expected: all tests PASS.

- [ ] **Step 6: Commit CLI**

Run:

```powershell
git add src/product_intel/cli.py tests/test_cli.py
git commit -m "feat: add daily report cli"
```

Expected: commit succeeds.

---

### Task 8: End-to-End Sample Run and Documentation Polish

**Files:**
- Modify: `C:/Users/Administrator/product-intel/README.md`
- Create by command: `C:/Users/Administrator/product-intel/reports/2026-06-06-daily-product-intel.md`
- Create by command: `C:/Users/Administrator/product-intel/data/opportunity-trends.csv`

- [ ] **Step 1: Install package in editable mode**

Run:

```powershell
cd C:\Users\Administrator\product-intel
python -m pip install -e ".[dev]"
```

Expected: package installs successfully.

- [ ] **Step 2: Run dry-run command**

Run:

```powershell
product-intel run --date 2026-06-06 --project-root C:\Users\Administrator\product-intel --dry-run
```

Expected: command prints a Markdown report to the terminal. Source failures are acceptable if Reddit blocks a request, because the CLI records them instead of crashing.

- [ ] **Step 3: Run write command**

Run:

```powershell
product-intel run --date 2026-06-06 --project-root C:\Users\Administrator\product-intel
```

Expected:

- `reports/2026-06-06-daily-product-intel.md` exists.
- `data/opportunity-trends.csv` exists.
- The report contains `# Daily Product Intelligence - 2026-06-06`.

- [ ] **Step 4: Update README with known limitations**

Modify `README.md` by adding this section:

```markdown
## Current Limitations

- Reddit is the only automated source in the MVP.
- Amazon, YouTube, Product Hunt, Kickstarter, and TikTok are manual validation links.
- Scores are heuristic research aids, not investment or inventory advice.
- The system is designed for early research and should not be used as the sole reason to buy inventory.
```

- [ ] **Step 5: Run final verification**

Run:

```powershell
pytest -v
git status --short
```

Expected:

- `pytest` reports all tests passing.
- `git status --short` shows README changes plus generated report and CSV.

- [ ] **Step 6: Commit final documentation and sample outputs**

Run:

```powershell
git add README.md reports/2026-06-06-daily-product-intel.md data/opportunity-trends.csv
git commit -m "docs: add sample product intel run"
```

Expected: commit succeeds.

---

## Self-Review

Spec coverage:

- Beginner context and USD 0-300 no-inventory stage are covered in README, scoring, and status decisions.
- US/CA/UK/AU market scope is covered in `config/sources.yaml` and CLI scoring calls.
- Home plus travel/outdoor/EDC category scope is covered in `config/sources.yaml` and `config/keywords.yaml`.
- Reddit demand source is covered by `collectors/reddit.py`.
- Amazon, YouTube, Product Hunt, Kickstarter, and TikTok validation are covered by `collectors/manual_sources.py`.
- Markdown report and CSV trend database are covered by `render.py`, `storage.py`, and CLI orchestration.
- Failure handling is covered by `run_daily`, which records source failures and continues.
- Opportunity statuses are covered by `scoring.py`.

Placeholder scan:

- The plan avoids placeholder implementation language and provides concrete file paths, commands, and code for each task.

Type consistency:

- `RawSignal`, `Opportunity`, `OpportunityScore`, `ValidationLink`, and `AppConfig` are defined in Task 2 and used consistently in later tasks.
- Status values are consistent: `observe`, `deep_dive`, `reject`, `sample_candidate`.
