"""
Abstract data feed interfaces.
Never invent prices or headlines.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone


@dataclass
class FeedResult:
    success: bool
    observations: List[Dict[str, Any]] = field(default_factory=list)
    error: Optional[str] = None
    source: str = "unknown"
    fetched_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MarketDataFeed(ABC):
    @abstractmethod
    def fetch(self, markets: List[str]) -> FeedResult:
        ...


class NewsFeed(ABC):
    @abstractmethod
    def fetch(self, query: str, max_results: int = 5) -> FeedResult:
        ...
