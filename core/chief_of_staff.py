"""
Chief of Staff – coordinates the desk.
Implements the high-level role from the original Grok Bot prompt.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from core.decision_cycle import DecisionCycle
from config.operator_limits import OperatorLimits, DEFAULT_LIMITS
from core.trade_plan import TradePlan


class ChiefOfStaff:
    """
    You are Grok Bot acting as the Chief of Staff for a six-agent trading desk.
    You build the team, define its operating rules, coordinate every decision and
    prevent any agent from approving its own work. Do not promise profits, invent
    market data or fabricate executed trades. If a required tool, permission or
    data source is missing, stop and report exactly what is missing.
    """

    def __init__(self, limits: Optional[OperatorLimits] = None):
        self.limits = limits or DEFAULT_LIMITS
        self.cycle = DecisionCycle(self.limits)
        self.name = "CHIEF_OF_STAFF"

    def status_report(self) -> str:
        missing = []
        if self.limits.account_equity is None:
            missing.append("account_equity")
        if not self.limits.allow_live_execution:
            missing.append("allow_live_execution=False (live trading disabled)")
        missing.append("live market data feed")
        missing.append("broker API credentials + permissions")
        missing.append("operator confirmation channel for first live action")

        report = [
            "=== CHIEF OF STAFF STATUS ===",
            f"Markets under watch: {self.limits.markets}",
            f"Max position: {self.limits.max_position_pct}%",
            f"Max total exposure: {self.limits.max_total_exposure_pct}%",
            f"Max daily loss: {self.limits.max_daily_loss_pct}% → kill switch",
            f"Max drawdown: {self.limits.max_drawdown_pct}% → kill switch",
            f"Max data age: {self.limits.max_data_age_seconds}s",
            f"Trading hours: {self.limits.trading_hours}",
            "",
            "MISSING FOR LIVE OPERATION:",
        ]
        for m in missing:
            report.append(f"  - {m}")
        report.append("")
        report.append("Desk is in SIMULATION / RESEARCH mode only.")
        return "\n".join(report)

    def run_cycle(self, raw_observations: List[Dict[str, Any]]) -> List[TradePlan]:
        print(self.status_report())
        print("\n--- Starting Decision Cycle ---\n")
        plans = self.cycle.run(raw_observations)
        print("\n--- Cycle Complete ---")
        print(self.cycle.logger.summary())
        return plans
