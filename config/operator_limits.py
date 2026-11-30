"""
Operator-defined limits. Never invent values.
Replace the placeholders with your real risk parameters before any live use.
"""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class OperatorLimits:
    markets: List[str]                     # e.g. ["BTC-USD", "ETH-USD", "NQ"]
    max_position_pct: float                # max size of any single position as % of equity
    max_total_exposure_pct: float          # max gross exposure as % of equity
    max_daily_loss_pct: float              # daily loss limit → kill switch
    max_drawdown_pct: float                # peak-to-trough → kill switch
    max_data_age_seconds: int              # reject signals older than this
    trading_hours: str                     # e.g. "00:00-23:59 UTC" or exchange hours
    allow_live_execution: bool = False     # must be explicitly True + operator confirm
    account_equity: Optional[float] = None # required for live sizing; None = missing


# Default safe simulation values – NOT for live trading
DEFAULT_LIMITS = OperatorLimits(
    markets=["BTC-USD", "ETH-USD"],
    max_position_pct=2.0,
    max_total_exposure_pct=10.0,
    max_daily_loss_pct=1.5,
    max_drawdown_pct=5.0,
    max_data_age_seconds=300,
    trading_hours="00:00-23:59 UTC",
    allow_live_execution=False,
    account_equity=None,  # deliberately missing for safety
)
