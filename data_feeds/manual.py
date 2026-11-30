"""
Manual / operator-supplied feed.
"""

from __future__ import annotations
from typing import List, Dict, Any
from .base import MarketDataFeed, NewsFeed, FeedResult


class ManualFeed(MarketDataFeed, NewsFeed):
    def __init__(self, preloaded: List[Dict[str, Any]] | None = None):
        self.preloaded = preloaded or []
        self.name = "MANUAL_FEED"

    def fetch(self, markets: List[str] | str = None, max_results: int = 5) -> FeedResult:
        if not self.preloaded:
            return FeedResult(
                success=False,
                error="No observations supplied to ManualFeed. Provide real data or configure a live provider.",
                source=self.name,
            )
        return FeedResult(
            success=True,
            observations=self.preloaded,
            source=self.name,
        )
