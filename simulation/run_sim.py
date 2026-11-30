#!/usr/bin/env python3
"""
Simulation runner – uses clearly labeled SIMULATED data only.
Never invents real prices or fills.
"""

from __future__ import annotations
import sys
from pathlib import Path

# Allow running from project root
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.chief_of_staff import ChiefOfStaff
from config.operator_limits import OperatorLimits


def main():
    # Operator limits for this simulation (still no real equity)
    limits = OperatorLimits(
        markets=["BTC-USD", "ETH-USD"],
        max_position_pct=2.0,
        max_total_exposure_pct=10.0,
        max_daily_loss_pct=1.5,
        max_drawdown_pct=5.0,
        max_data_age_seconds=300,
        trading_hours="00:00-23:59 UTC",
        allow_live_execution=False,   # hard safety
        account_equity=None,          # deliberately missing → Risk will block sizing
    )

    chief = ChiefOfStaff(limits)

    # SIMULATED observations only – clearly marked
    # In real use these would come from a verified data feed or X search tool.
    simulated_observations = [
        {
            "asset": "BTC",
            "market": "BTC-USD",
            "signal_type": "volume",
            "description": "SIMULATED: unusual volume spike detected in last 5 minutes (synthetic data for demo only)",
            "timestamp": "2026-11-30T08:00:00+00:00",
            "data_age_seconds": 45,
            "source_links": ["https://example.com/sim-feed/btc-volume (SIMULATED)"],
            "raw_data": {"volume_zscore": 3.2, "note": "FAKE DATA"},
            "is_simulated": True,
        },
        {
            "asset": "ETH",
            "market": "ETH-USD",
            "signal_type": "news",
            "description": "SIMULATED: synthetic news event for demo – not a real headline",
            "timestamp": "2026-11-30T08:01:00+00:00",
            "data_age_seconds": 30,
            "source_links": ["https://example.com/sim-news (SIMULATED)"],
            "raw_data": {"headline": "FAKE NEWS FOR SIMULATION"},
            "is_simulated": True,
        },
    ]

    plans = chief.run_cycle(simulated_observations)

    print("\n\n=== FINAL PLAN STATUSES ===")
    for i, p in enumerate(plans, 1):
        print(f"\nPlan {i}: {p.asset} | Status: {p.status.value}")
        if p.rejection_reasons:
            print("  Reasons:", p.rejection_reasons)
        print("  Approvals:", p.approvals)
        print("  Risk notes:", p.risk_notes)
        print("  Original reasoning keys:", list(p.original_reasoning.keys()))


if __name__ == "__main__":
    main()
