from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Protocol

import requests

from product_intel.models import CategoryConfig, RawSignal, RedditConfig


class HttpSession(Protocol):
    def get(self, url: str, headers: dict[str, str], params: dict[str, object], timeout: int):
        ...


class RedditCollector:
    def __init__(
        self,
        reddit_config: RedditConfig,
        session: HttpSession | None = None,
        now: datetime | None = None,
    ) -> None:
        self.reddit_config = reddit_config
        self.session = session or requests.Session()
        self.now = now
        self.failures: list[str] = []

    def collect_category(self, category: CategoryConfig) -> list[RawSignal]:
        signals: list[RawSignal] = []
        self.failures = []
        cutoff = self._current_time() - timedelta(hours=self.reddit_config.lookback_hours)
        for subreddit in category.subreddits:
            try:
                signals.extend(self._collect_subreddit(category.key, subreddit, cutoff))
            except Exception as exc:
                self.failures.append(f"Reddit r/{subreddit}: {exc}")
        return signals

    def _collect_subreddit(self, category_key: str, subreddit: str, cutoff: datetime) -> list[RawSignal]:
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
            if child.get("data") and self._is_valid_post(child["data"], cutoff)
        ]

    def _map_post(self, category_key: str, subreddit: str, data: dict) -> RawSignal:
        permalink = data["permalink"]
        created_at = self._created_at(data)
        return RawSignal(
            source_platform="reddit",
            source_community=subreddit,
            source_url=f"https://www.reddit.com{permalink}",
            title=data["title"].strip(),
            body=data.get("selftext") if isinstance(data.get("selftext"), str) else "",
            created_at=created_at or datetime.fromtimestamp(0, tz=timezone.utc),
            score=self._safe_int(data.get("score", 0)),
            comments_count=self._safe_int(data.get("num_comments", 0)),
            category_key=category_key,
        )

    def _current_time(self) -> datetime:
        current = self.now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            return current.replace(tzinfo=timezone.utc)
        return current.astimezone(timezone.utc)

    def _is_valid_post(self, data: dict, cutoff: datetime) -> bool:
        if data.get("stickied") is True:
            return False

        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            return False
        if title.strip() in {"[deleted]", "[removed]"}:
            return False

        selftext = data.get("selftext")
        if isinstance(selftext, str) and selftext.strip() in {"[deleted]", "[removed]"}:
            return False

        permalink = data.get("permalink")
        if not isinstance(permalink, str) or not permalink.startswith("/r/"):
            return False

        created_at = self._created_at(data)
        if created_at is None:
            return False
        return created_at >= cutoff

    def _created_at(self, data: dict) -> datetime | None:
        try:
            created_utc = float(data.get("created_utc"))
        except (TypeError, ValueError):
            return None
        if not math.isfinite(created_utc):
            return None
        try:
            return datetime.fromtimestamp(created_utc, tz=timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None

    def _safe_int(self, value: object) -> int:
        if isinstance(value, bool):
            return 0
        try:
            return int(value)
        except (TypeError, ValueError, OverflowError):
            return 0
