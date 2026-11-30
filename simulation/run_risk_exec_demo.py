#!/usr/bin/env python3
"""Demo of advanced risk management algorithms and order execution strategies."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from risk_management import PositionSizer, fixed_fractional_size, atr_volatility_size, fractional_kelly, SizingInputs
from execution import market_order, twap_plan, iceberg_plan, ExecutionEngine
from config.operator_limits import OperatorLimits
from core.chief_of_staff import ChiefOfStaff
from brokers.paper import PaperBroker

def demo_sizers():
    print("\n" + "=" * 70)
    print("POSITION SIZING ALGORITHMS")
    print("=" * 70)
    equity, entry, stop, atr = 50_000.0, 100.0, 97.0, 1.8
    print("\n1. Fixed Fractional")
    r = fixed_fractional_size(SizingInputs(equity=equity, entry_price=entry, stop_price=stop, risk_pct=1.0))
    print(f"   qty={r.quantity:.2f} notional=${r.notional:.2f}")
    print("\n2. ATR Volatility")
    r = atr_volatility_size(SizingInputs(equity=equity, entry_price=entry, atr=atr, atr_multiplier=2.0, risk_pct=1.0))
    print(f"   qty={r.quantity:.2f} notes={r.notes}")
    print("\n3. Fractional Kelly")
    r = fractional_kelly(SizingInputs(equity=equity, entry_price=entry, stop_price=stop, win_rate=0.55, avg_win=1.5, avg_loss=1.0, kelly_fraction=0.5))
    print(f"   qty={r.quantity:.2f} notes={r.notes}")

def demo_execution():
    print("\n" + "=" * 70)
    print("ORDER EXECUTION STRATEGIES")
    print("=" * 70)
    p = market_order("BTC", "BTC-USD", "buy", 1000.0)
    print(f"Market: children={len(p.children)}")
    p = twap_plan("BTC", "BTC-USD", "buy", 1000.0, duration_minutes=30, num_slices=6)
    print(f"TWAP: children={len(p.children)}")
    p = iceberg_plan("BTC", "BTC-USD", "buy", 1000.0, display_quantity=100.0)
    print(f"Iceberg: children={len(p.children)}")

def demo_full_cycle():
    print("\n" + "=" * 70)
    print("FULL DESK CYCLE")
    print("=" * 70)
    limits = OperatorLimits(markets=["BTC-USD"], max_position_pct=2.0, max_total_exposure_pct=10.0,
        max_daily_loss_pct=1.5, max_drawdown_pct=5.0, max_data_age_seconds=300,
        trading_hours="00:00-23:59 UTC", account_equity=50_000.0, allow_live_execution=True,
        operator_confirmation_token="CONFIRM-LIVE-2026", broker_api_key="REDACTED",
        broker_api_secret="REDACTED", broker_name="paper", market_data_provider="manual")
    chief = ChiefOfStaff(limits, broker=PaperBroker(50000.0))
    chief.cycle.risk.set_market_context(entry_price=95000.0, stop_price=93000.0, atr=1200.0)
    observations = [{"asset": "BTC", "market": "BTC-USD", "signal_type": "volume",
        "description": "Operator-supplied observation", "timestamp": "2026-11-30T08:20:00+00:00",
        "data_age_seconds": 15, "source_links": ["operator-manual-entry"], "raw_data": {}, "is_simulated": True}]
    plans = chief.run_cycle(observations, confirmation_token="CONFIRM-LIVE-2026")
    for p in plans:
        print(f"Final: {p.asset} status={p.status.value} size={p.maximum_position_size}")
        print(f"  risk_notes={p.risk_notes[:120]}")

if __name__ == "__main__":
    demo_sizers()
    demo_execution()
    demo_full_cycle()
