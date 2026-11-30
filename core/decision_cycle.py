"""
Decision Cycle – strict sequence. No agent may skip a stage or approve its own work beyond its role.
"""

from __future__ import annotations
from typing import List, Dict, Any
from agents import Scout, Analyst, Skeptic, Risk, Executor, Logger
from agents.scout import Signal
from core.trade_plan import TradePlan, PlanStatus
from config.operator_limits import OperatorLimits


class DecisionCycle:
    def __init__(self, limits: OperatorLimits, log_dir: str = "logs"):
        self.limits = limits
        self.scout = Scout(limits.markets, limits.max_data_age_seconds)
        self.analyst = Analyst()
        self.skeptic = Skeptic(limits.max_data_age_seconds)
        self.risk = Risk(limits)
        self.executor = Executor(limits)
        self.logger = Logger(log_dir)

    def run(self, raw_observations: List[Dict[str, Any]]) -> List[TradePlan]:
        """
        Full cycle for every candidate signal.
        """
        self.logger.record("CYCLE_START", extra={"markets": self.limits.markets})

        # 1. SCOUT
        if not raw_observations:
            msg = self.scout.report_missing()
            self.logger.record("SCOUT_NO_DATA", extra={"message": msg})
            print(msg)
            return []

        signals = self.scout.surface(raw_observations)
        self.logger.record("SCOUT_SURFACED", extra={"count": len(signals)})

        plans: List[TradePlan] = []
        for signal in signals:
            # 2. ANALYST
            plan = self.analyst.investigate(signal)
            self.logger.record("ANALYST_THESIS", plan)

            # 3. SKEPTIC
            plan = self.skeptic.attempt_reject(plan)
            self.logger.record("SKEPTIC_REVIEW", plan)
            if plan.status == PlanStatus.REJECTED:
                plans.append(plan)
                continue

            # 4. RISK
            plan = self.risk.check(plan)
            self.logger.record("RISK_CHECK", plan)
            if plan.status in (PlanStatus.BLOCKED, PlanStatus.KILL_SWITCH):
                plans.append(plan)
                continue

            # 5. EXECUTOR
            plan = self.executor.prepare(plan)
            self.logger.record("EXECUTOR_PREPARE", plan)

            # 6. LOGGER already recorded every step
            plans.append(plan)

        self.logger.record("CYCLE_END", extra={"plans": len(plans)})
        return plans
