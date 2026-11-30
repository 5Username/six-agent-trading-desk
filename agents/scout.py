"""
SCOUT – Surfaces unusual movements. Never recommends or executes a trade.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone


@dataclass
class Signal:
    asset: str
    market: str
    signal_type: str          # price, volume, volatility, news, event
    description: str
    timestamp: str
    data_age_seconds: float
    source_links: List[str]
    raw_data: Dict[str, Any]
    is_simulated: bool = True


class Scout:
    def __init__(self, markets: List[str], max_data_age_seconds: int = 300):
        self.markets = markets
        self.max_data_age_seconds = max_data_age_seconds
        self.name = "SCOUT"

    def surface(self, raw_observations: List[Dict[str, Any]]) -> List[Signal]:
        """
        Accept only external observations. Never invent price/volume/news.
        If no real data feed is provided, return empty list and report missing source.
        """
        signals: List[Signal] = []
        for obs in raw_observations:
            if obs.get("market") not in self.markets:
                continue
            age = obs.get("data_age_seconds", 9999)
            if age > self.max_data_age_seconds:
                continue  # stale – skip
            signals.append(Signal(
                asset=obs["asset"],
                market=obs["market"],
                signal_type=obs.get("signal_type", "unknown"),
                description=obs.get("description", ""),
                timestamp=obs.get("timestamp", datetime.now(timezone.utc).isoformat()),
                data_age_seconds=age,
                source_links=obs.get("source_links", []),
                raw_data=obs.get("raw_data", {}),
                is_simulated=obs.get("is_simulated", True),
            ))
        return signals

    def report_missing(self) -> str:
        return (
            f"[{self.name}] REQUIRED DATA SOURCE MISSING: "
            "No live market data feed, news API, or X search connector provided. "
            "Cannot surface real signals. Simulation mode only."
        )
