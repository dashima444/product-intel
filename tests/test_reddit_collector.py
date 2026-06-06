import json
from datetime import datetime, timezone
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


class FailingResponse:
    def raise_for_status(self):
        raise RuntimeError("HTTP 503")


class FakeSession:
    def __init__(self, payload: dict):
        self.payload = payload
        self.calls = []

    def get(self, url, headers, params, timeout):
        self.calls.append((url, headers, params, timeout))
        return FakeResponse(self.payload)


class DispatchSession:
    def __init__(self, responses: dict[str, object]):
        self.responses = responses
        self.calls = []

    def get(self, url, headers, params, timeout):
        self.calls.append((url, headers, params, timeout))
        for subreddit, response in self.responses.items():
            if f"/r/{subreddit}/" in url:
                return response
        raise AssertionError(f"Unexpected URL: {url}")


def reddit_config(lookback_hours: int = 48) -> RedditConfig:
    return RedditConfig(
        user_agent="test-agent",
        limit_per_subreddit=25,
        lookback_hours=lookback_hours,
    )


def category() -> CategoryConfig:
    return CategoryConfig(
        key="home",
        label="Home",
        subreddits=["HomeImprovement"],
    )


def multi_subreddit_category() -> CategoryConfig:
    return CategoryConfig(
        key="home",
        label="Home",
        subreddits=["HomeImprovement", "CleaningTips"],
    )


def listing(*posts: dict) -> dict:
    return {"data": {"children": [{"data": post} for post in posts]}}


def post(**overrides) -> dict:
    values = {
        "title": "Looking for a compact sink-side organizer",
        "selftext": "I need something easy to clean for a tiny kitchen.",
        "created_utc": 1780747200,
        "score": 22,
        "num_comments": 9,
        "permalink": "/r/HomeImprovement/comments/example/compact_sink_organizer/",
    }
    values.update(overrides)
    return values


def test_reddit_collector_maps_listing_to_raw_signal():
    payload = json.loads(Path("tests/fixtures/reddit_homeimprovement.json").read_text(encoding="utf-8"))
    session = FakeSession(payload)
    collector = RedditCollector(
        reddit_config=reddit_config(),
        session=session,
    )

    signals = collector.collect_category(category())

    assert len(signals) == 1
    assert signals[0].title == "Looking for a compact sink-side organizer"
    assert signals[0].source_community == "HomeImprovement"
    assert signals[0].source_url.startswith("https://www.reddit.com/r/HomeImprovement")
    assert session.calls[0][1]["User-Agent"] == "test-agent"


def test_reddit_collector_continues_when_one_subreddit_fails():
    session = DispatchSession(
        {
            "HomeImprovement": FakeResponse(listing(post(title="successful signal"))),
            "CleaningTips": FailingResponse(),
        }
    )
    collector = RedditCollector(
        reddit_config=reddit_config(),
        session=session,
        now=datetime(2026, 6, 6, 12, 0, tzinfo=timezone.utc),
    )

    signals = collector.collect_category(multi_subreddit_category())

    assert [signal.title for signal in signals] == ["successful signal"]
    assert collector.failures == ["Reddit r/CleaningTips: HTTP 503"]


def test_reddit_collector_filters_posts_older_than_lookback():
    now = datetime(2026, 6, 6, 12, 0, tzinfo=timezone.utc)
    session = FakeSession(
        listing(
            post(title="recent", created_utc=1780574400),
            post(title="old", created_utc=1780401599),
        )
    )
    collector = RedditCollector(
        reddit_config=reddit_config(lookback_hours=48),
        session=session,
        now=now,
    )

    signals = collector.collect_category(category())

    assert [signal.title for signal in signals] == ["recent"]


def test_reddit_collector_skips_placeholder_and_bad_permalink_posts():
    session = FakeSession(
        listing(
            post(title="valid"),
            post(title="stickied", stickied=True),
            post(title="[deleted]"),
            post(title="[removed]"),
            post(title="deleted selftext", selftext="[deleted]"),
            post(title="removed selftext", selftext="[removed]"),
            post(title="   "),
            post(title="missing permalink", permalink=None),
            post(title="bad permalink", permalink="https://www.reddit.com/r/HomeImprovement/comments/example/"),
        )
    )
    collector = RedditCollector(
        reddit_config=reddit_config(),
        session=session,
        now=datetime(2026, 6, 6, 12, 0, tzinfo=timezone.utc),
    )

    signals = collector.collect_category(category())

    assert [signal.title for signal in signals] == ["valid"]


def test_reddit_collector_skips_posts_with_invalid_created_utc():
    session = FakeSession(
        listing(
            post(title="bad created", created_utc="not-a-timestamp"),
            post(title="overflow created", created_utc="1e999"),
            post(title="valid"),
        )
    )
    collector = RedditCollector(
        reddit_config=reddit_config(),
        session=session,
        now=datetime(2026, 6, 6, 12, 0, tzinfo=timezone.utc),
    )

    signals = collector.collect_category(category())

    assert [signal.title for signal in signals] == ["valid"]


def test_reddit_collector_defaults_malformed_engagement_to_zero():
    session = FakeSession(listing(post(score="not-a-score", num_comments=None)))
    collector = RedditCollector(
        reddit_config=reddit_config(),
        session=session,
        now=datetime(2026, 6, 6, 12, 0, tzinfo=timezone.utc),
    )

    signals = collector.collect_category(category())

    assert len(signals) == 1
    assert signals[0].score == 0
    assert signals[0].comments_count == 0


def test_reddit_collector_defaults_infinite_engagement_to_zero():
    session = FakeSession(listing(post(score=float("inf"), num_comments=float("inf"))))
    collector = RedditCollector(
        reddit_config=reddit_config(),
        session=session,
        now=datetime(2026, 6, 6, 12, 0, tzinfo=timezone.utc),
    )

    signals = collector.collect_category(category())

    assert len(signals) == 1
    assert signals[0].score == 0
    assert signals[0].comments_count == 0
