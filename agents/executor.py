"""
EXECUTOR – Prepares orders only from a fully signed plan.
Requires Analyst + Skeptic + Risk approvals.
Requires explicit operator confirmation before any live action.
Never invents fills.
"""

from __future__ import annotations
from typing import Optional
from core.trade_plan import TradePlan, PlanStatus
from config.operator_limits import OperatorLimits
from core.operator_confirm import OperatorConfirmation
from brokers.base import Broker, OrderRequest
from brokers.paper import PaperBroker


class Executor:
    def __init__(self, limits: OperatorLimits, broker: Optional[Broker] = None):
        self.name = "EXECUTOR"
        self.limits = limits
        self.confirmation = OperatorConfirmation(limits)
        self.broker = broker or PaperBroker(starting_equity=limits.account_equity)

    def prepare(self, plan: TradePlan, confirmation_token: Optional[str] = None) -> TradePlan:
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

        confirm = self.confirmation.request_live_unlock(confirmation_token)
        if not confirm.allowed:
            plan.status = PlanStatus.BLOCKED
            plan.rejection_reasons.append(confirm.reason)
            plan.original_reasoning[self.name] = confirm.reason
            return plan

        live_missing = self.limits.missing_for_live()
        if live_missing:
            plan.mark_blocked(f"Live requirements still missing: {live_missing}")
            plan.original_reasoning[self.name] = plan.rejection_reasons[-1]
            return plan

        if isinstance(self.broker, PaperBroker) or self.limits.broker_name == "paper":
            plan.status = PlanStatus.BLOCKED
            plan.rejection_reasons.append(
                "Broker is PaperBroker or broker_name='paper'. No real order will be sent. "
                "Supply a real Broker implementation + credentials to enable live fills."
            )
            plan.original_reasoning[self.name] = plan.rejection_reasons[-1]
            return plan

        req = OrderRequest(
            asset=plan.asset,
            market=plan.market,
            side="buy",
            quantity=plan.maximum_position_size,
            metadata={"plan_status": plan.status.value},
        )
        result = self.broker.place_order(req)
        plan.original_reasoning[self.name] = (
            f"Broker response: success={result.success} status={result.status} "
            f"msg={result.message} is_simulated={result.is_simulated}"
        )
        if not result.success or result.is_simulated:
            plan.mark_blocked(result.message or "Broker rejected or returned simulated fill")
        else:
            plan.status = PlanStatus.APPROVED
        return plan
