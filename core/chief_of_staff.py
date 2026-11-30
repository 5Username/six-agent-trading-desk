"""
Chief of Staff – coordinates the desk.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from core.decision_cycle import DecisionCycle
from config.operator_limits import OperatorLimits, DEFAULT_LIMITS
from core.trade_plan import TradePlan
from core.operator_confirm import OperatorConfirmation
from brokers.paper import PaperBroker
from brokers.base import Broker


class ChiefOfStaff:
    """
    You are Grok Bot acting as the Chief of Staff for a six-agent trading desk.
    You build the team, define its operating rules, coordinate every decision and
    prevent any agent from approving its own work. Do not promise profits, invent
    market data or fabricate executed trades. If a required tool, permission or
    data source is missing, stop and report exactly what is missing.
    """

    def __init__(
        self,
        limits: Optional[OperatorLimits] = None,
        broker: Optional[Broker] = None,
    ):
        self.limits = limits or DEFAULT_LIMITS
        self.broker = broker or PaperBroker(starting_equity=self.limits.account_equity)
        self.cycle = DecisionCycle(self.limits, broker=self.broker)
        self.confirmation = OperatorConfirmation(self.limits)
        self.name = "CHIEF_OF_STAFF"

    def status_report(self) -> str:
        missing = self.limits.missing_for_live()
        report = [
            "=== CHIEF OF STAFF STATUS ===",
            f"Markets under watch: {self.limits.markets}",
            f"Max position: {self.limits.max_position_pct}%",
            f"Max total exposure: {self.limits.max_total_exposure_pct}%",
            f"Max daily loss: {self.limits.max_daily_loss_pct}% → kill switch",
            f"Max drawdown: {self.limits.max_drawdown_pct}% → kill switch",
            f"Max data age: {self.limits.max_data_age_seconds}s",
            f"Trading hours: {self.limits.trading_hours}",
            f"Account equity: {self.limits.account_equity}",
            f"allow_live_execution: {self.limits.allow_live_execution}",
            f"Broker: {self.limits.broker_name or type(self.broker).__name__}",
            f"Market data provider: {self.limits.market_data_provider or 'none'}",
            "",
        ]
        if missing:
            report.append("MISSING FOR LIVE OPERATION:")
            for m in missing:
                report.append(f"  - {m}")
            report.append("")
            report.append("Desk remains in SIMULATION / RESEARCH mode until all items above are supplied.")
        else:
            report.append("All live-operation fields are present. Operator confirmation still required at execution time.")
        return "\n".join(report)

    def run_cycle(
        self,
        raw_observations: List[Dict[str, Any]],
        confirmation_token: Optional[str] = None,
    ) -> List[TradePlan]:
        print(self.status_report())
        print("\n--- Starting Decision Cycle ---\n")
        plans = self.cycle.run(raw_observations, confirmation_token=confirmation_token)
        print("\n--- Cycle Complete ---")
        print(self.cycle.logger.summary())
        return plans
