"""
Decision Cycle – strict sequence.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from agents import Scout, Analyst, Skeptic, Risk, Executor, Logger
from core.trade_plan import TradePlan, PlanStatus
from config.operator_limits import OperatorLimits
from brokers.base import Broker
from brokers.paper import PaperBroker


class DecisionCycle:
    def __init__(self, limits: OperatorLimits, log_dir: str = "logs", broker: Optional[Broker] = None):
        self.limits = limits
        self.scout = Scout(limits.markets, limits.max_data_age_seconds)
        self.analyst = Analyst()
        self.skeptic = Skeptic(limits.max_data_age_seconds)
        self.risk = Risk(limits)
        self.executor = Executor(limits, broker=broker or PaperBroker(starting_equity=limits.account_equity))
        self.logger = Logger(log_dir)

    def run(
        self,
        raw_observations: List[Dict[str, Any]],
        confirmation_token: Optional[str] = None,
    ) -> List[TradePlan]:
        self.logger.record("CYCLE_START", extra={"markets": self.limits.markets})

        if not raw_observations:
            msg = self.scout.report_missing()
            self.logger.record("SCOUT_NO_DATA", extra={"message": msg})
            print(msg)
            return []

        signals = self.scout.surface(raw_observations)
        self.logger.record("SCOUT_SURFACED", extra={"count": len(signals)})

        plans: List[TradePlan] = []
        for signal in signals:
            plan = self.analyst.investigate(signal)
            self.logger.record("ANALYST_THESIS", plan)

            plan = self.skeptic.attempt_reject(plan)
            self.logger.record("SKEPTIC_REVIEW", plan)
            if plan.status == PlanStatus.REJECTED:
                plans.append(plan)
                continue

            plan = self.risk.check(plan)
            self.logger.record("RISK_CHECK", plan)
            if plan.status in (PlanStatus.BLOCKED, PlanStatus.KILL_SWITCH):
                plans.append(plan)
                continue

            plan = self.executor.prepare(plan, confirmation_token=confirmation_token)
            self.logger.record("EXECUTOR_PREPARE", plan)

            plans.append(plan)

        self.logger.record("CYCLE_END", extra={"plans": len(plans)})
        return plans
