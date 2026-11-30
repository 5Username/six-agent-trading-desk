#!/usr/bin/env python3
"""
Simulation runner – demonstrates both incomplete and fully-configured live paths.
Never invents real prices or fills. Even when all flags are set, the default broker is PaperBroker.
"""

from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.chief_of_staff import ChiefOfStaff
from config.operator_limits import OperatorLimits
from brokers.paper import PaperBroker


def run_incomplete():
    print("\n" + "=" * 70)
    print("SCENARIO A – Incomplete configuration (expected: block / reject)")
    print("=" * 70)
    limits = OperatorLimits(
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
    chief = ChiefOfStaff(limits)
    observations = [
        {
            "asset": "BTC",
            "market": "BTC-USD",
            "signal_type": "volume",
            "description": "SIMULATED: volume spike (demo only)",
            "timestamp": "2026-11-30T08:00:00+00:00",
            "data_age_seconds": 45,
            "source_links": ["https://example.com/sim (SIMULATED)"],
            "raw_data": {"note": "FAKE"},
            "is_simulated": True,
        }
    ]
    return chief.run_cycle(observations)


def run_fully_configured_but_paper():
    print("\n" + "=" * 70)
    print("SCENARIO B – All live fields present + operator token, still PaperBroker")
    print("=" * 70)
    limits = OperatorLimits(
        markets=["BTC-USD", "ETH-USD"],
        max_position_pct=2.0,
        max_total_exposure_pct=10.0,
        max_daily_loss_pct=1.5,
        max_drawdown_pct=5.0,
        max_data_age_seconds=300,
        trading_hours="00:00-23:59 UTC",
        account_equity=50_000.0,
        allow_live_execution=True,
        operator_confirmation_token="CONFIRM-LIVE-2026",
        broker_api_key="REDACTED_KEY_FROM_ENV",
        broker_api_secret="REDACTED_SECRET_FROM_ENV",
        broker_name="paper",
        market_data_provider="manual",
        x_bearer_token=None,
    )
    broker = PaperBroker(starting_equity=limits.account_equity)
    chief = ChiefOfStaff(limits, broker=broker)

    observations = [
        {
            "asset": "BTC",
            "market": "BTC-USD",
            "signal_type": "volume",
            "description": "Operator-supplied observation for demo (still synthetic)",
            "timestamp": "2026-11-30T08:00:00+00:00",
            "data_age_seconds": 20,
            "source_links": ["operator-manual-entry"],
            "raw_data": {"note": "operator provided"},
            "is_simulated": True,
        }
    ]
    return chief.run_cycle(observations, confirmation_token="CONFIRM-LIVE-2026")


def main():
    plans_a = run_incomplete()
    print("\n=== SCENARIO A FINAL ===")
    for p in plans_a:
        print(f"  {p.asset}: {p.status.value} | {p.rejection_reasons}")

    plans_b = run_fully_configured_but_paper()
    print("\n=== SCENARIO B FINAL ===")
    for p in plans_b:
        print(f"  {p.asset}: {p.status.value} | reasons={p.rejection_reasons}")
        print(f"  size={p.maximum_position_size} | approvals={p.approvals}")
        print(f"  reasoning keys={list(p.original_reasoning.keys())}")


if __name__ == "__main__":
    main()
