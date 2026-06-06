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
