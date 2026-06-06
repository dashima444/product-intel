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
