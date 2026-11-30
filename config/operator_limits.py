"""
Operator-defined limits and live-operation credentials.

CRITICAL RULES
- Never invent account equity, API keys, or market data.
- All sensitive values are loaded from environment variables or explicit constructor args.
- allow_live_execution defaults to False and requires an explicit operator confirmation token.
"""

from __future__ import annotations
import os
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class OperatorLimits:
    markets: List[str]
    max_position_pct: float
    max_total_exposure_pct: float
    max_daily_loss_pct: float
    max_drawdown_pct: float
    max_data_age_seconds: int
    trading_hours: str

    # Live-operation fields (never invent these)
    account_equity: Optional[float] = None
    allow_live_execution: bool = False
    operator_confirmation_token: Optional[str] = None
    broker_api_key: Optional[str] = None
    broker_api_secret: Optional[str] = None
    broker_name: Optional[str] = None
    x_bearer_token: Optional[str] = None
    market_data_provider: Optional[str] = None

    def missing_for_live(self) -> List[str]:
        missing = []
        if self.account_equity is None or self.account_equity <= 0:
            missing.append("account_equity (positive float required)")
        if not self.allow_live_execution:
            missing.append("allow_live_execution=True")
        if not self.operator_confirmation_token:
            missing.append("operator_confirmation_token (explicit confirmation required)")
        if not self.broker_api_key or not self.broker_api_secret:
            missing.append("broker_api_key + broker_api_secret")
        if not self.broker_name:
            missing.append("broker_name")
        if not self.market_data_provider:
            missing.append("market_data_provider")
        return missing

    def is_live_ready(self) -> bool:
        return len(self.missing_for_live()) == 0

    @classmethod
    def from_env(cls) -> "OperatorLimits":
        def _float(name: str, default: Optional[float] = None) -> Optional[float]:
            v = os.getenv(name)
            if v is None or v.strip() == "":
                return default
            try:
                return float(v)
            except ValueError:
                return default

        def _bool(name: str, default: bool = False) -> bool:
            v = os.getenv(name, "").strip().lower()
            if v in ("1", "true", "yes", "on"):
                return True
            if v in ("0", "false", "no", "off"):
                return False
            return default

        markets_raw = os.getenv("TD_MARKETS", "BTC-USD,ETH-USD")
        markets = [m.strip() for m in markets_raw.split(",") if m.strip()]

        return cls(
            markets=markets,
            max_position_pct=_float("TD_MAX_POSITION_PCT", 2.0) or 2.0,
            max_total_exposure_pct=_float("TD_MAX_TOTAL_EXPOSURE_PCT", 10.0) or 10.0,
            max_daily_loss_pct=_float("TD_MAX_DAILY_LOSS_PCT", 1.5) or 1.5,
            max_drawdown_pct=_float("TD_MAX_DRAWDOWN_PCT", 5.0) or 5.0,
            max_data_age_seconds=int(_float("TD_MAX_DATA_AGE_SECONDS", 300) or 300),
            trading_hours=os.getenv("TD_TRADING_HOURS", "00:00-23:59 UTC"),
            account_equity=_float("TD_ACCOUNT_EQUITY"),
            allow_live_execution=_bool("TD_ALLOW_LIVE_EXECUTION", False),
            operator_confirmation_token=os.getenv("TD_OPERATOR_CONFIRMATION_TOKEN"),
            broker_api_key=os.getenv("TD_BROKER_API_KEY"),
            broker_api_secret=os.getenv("TD_BROKER_API_SECRET"),
            broker_name=os.getenv("TD_BROKER_NAME"),
            x_bearer_token=os.getenv("TD_X_BEARER_TOKEN"),
            market_data_provider=os.getenv("TD_MARKET_DATA_PROVIDER"),
        )


DEFAULT_LIMITS = OperatorLimits(
    markets=["BTC-USD", "ETH-USD"],
    max_position_pct=2.0,
    max_total_exposure_pct=10.0,
    max_daily_loss_pct=1.5,
    max_drawdown_pct=5.0,
    max_data_age_seconds=300,
    trading_hours="00:00-23:59 UTC",
    allow_live_execution=False,
    account_equity=None,
)
