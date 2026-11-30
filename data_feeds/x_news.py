"""
X (Twitter) news / event feed adapter.
Never invents posts.
"""

from __future__ import annotations
from typing import Optional
from .base import NewsFeed, FeedResult


class XNewsFeed(NewsFeed):
    def __init__(self, bearer_token: Optional[str] = None):
        self.bearer_token = bearer_token
        self.name = "X_NEWS_FEED"

    def fetch(self, query: str, max_results: int = 5) -> FeedResult:
        if not self.bearer_token:
            return FeedResult(
                success=False,
                error=(
                    "MISSING: TD_X_BEARER_TOKEN (or constructor bearer_token). "
                    "Cannot query X API. Use ManualFeed with verified observations or supply a real token."
                ),
                source=self.name,
            )
        return FeedResult(
            success=False,
            error=(
                "X bearer token is present but this build does not perform live HTTP calls to X. "
                "Wire a real X client or inject verified observations via ManualFeed / Scout."
            ),
            source=self.name,
        )
