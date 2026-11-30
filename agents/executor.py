"""
EXECUTOR – Prepares orders only from a fully signed plan.
Requires Analyst + Skeptic + Risk approvals.
Requires explicit operator confirmation before any live action.
Never invents fills.
"""

from __future__ import annotations
from core.trade_plan import TradePlan, PlanStatus
from config.operator_limits import OperatorLimits


class Executor:
    def __init__(self, limits: OperatorLimits):
        self.name = "EXECUTOR"
        self.limits = limits

    def prepare(self, plan: TradePlan) -> TradePlan:
        missing = []
        for agent in plan.required_approvals:
            if not plan.approvals.get(agent, False):
                missing.append(agent)

        if missing:
            plan.mark_blocked(f"Missing required approvals: {missing}")
            plan.original_reasoning[self.name] = f"Cannot prepare order – missing {missing}"
            return plan

        if plan.status in (PlanStatus.REJECTED, PlanStatus.BLOCKED, PlanStatus.KILL_SWITCH):
            plan.original_reasoning[self.name] = f"Plan status is {plan.status.value} – no order prepared"
            return plan

        if not self.limits.allow_live_execution:
            plan.status = PlanStatus.BLOCKED
            plan.rejection_reasons.append(
                "LIVE EXECUTION DISABLED by operator (allow_live_execution=False). "
                "Order would be prepared only after explicit enable + operator confirmation."
            )
            plan.original_reasoning[self.name] = (
                "Simulation / paper mode. No real order sent. "
                "To go live: set allow_live_execution=True AND provide broker credentials "
                "AND confirm the first action via operator channel."
            )
            return plan

        # Real path would call broker API here.
        # We deliberately stop and report.
        plan.mark_blocked(
            "MISSING: broker API credentials + trading permission + operator confirmation channel. "
            "Cannot place live orders."
        )
        plan.original_reasoning[self.name] = plan.rejection_reasons[-1]
        return plan
