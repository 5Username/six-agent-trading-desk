"""
RISK – Calculates position size from equity + operator limits.
May reduce or block. May NEVER increase size.
"""

from __future__ import annotations
from core.trade_plan import TradePlan, PlanStatus
from config.operator_limits import OperatorLimits


class Risk:
    def __init__(self, limits: OperatorLimits):
        self.name = "RISK"
        self.limits = limits
        self.daily_pnl_pct: float = 0.0
        self.current_drawdown_pct: float = 0.0
        self.current_exposure_pct: float = 0.0

    def check(self, plan: TradePlan) -> TradePlan:
        notes = []

        if self.daily_pnl_pct <= -self.limits.max_daily_loss_pct:
            plan.status = PlanStatus.KILL_SWITCH
            plan.rejection_reasons.append(
                f"Kill switch: daily loss {self.daily_pnl_pct}% reached limit -{self.limits.max_daily_loss_pct}%"
            )
            plan.approvals[self.name] = False
            plan.risk_notes = "KILL SWITCH ACTIVE"
            return plan

        if self.current_drawdown_pct >= self.limits.max_drawdown_pct:
            plan.status = PlanStatus.KILL_SWITCH
            plan.rejection_reasons.append(
                f"Kill switch: drawdown {self.current_drawdown_pct}% >= {self.limits.max_drawdown_pct}%"
            )
            plan.approvals[self.name] = False
            plan.risk_notes = "KILL SWITCH ACTIVE"
            return plan

        equity = self.limits.account_equity
        if equity is None or equity <= 0:
            plan.mark_blocked("MISSING: account_equity – cannot calculate position size. Set TD_ACCOUNT_EQUITY or pass a positive float.")
            plan.approvals[self.name] = False
            plan.risk_notes = "Blocked: no valid account equity supplied by operator"
            plan.original_reasoning[self.name] = plan.risk_notes
            return plan

        max_size = equity * (self.limits.max_position_pct / 100.0)
        remaining_exposure = equity * (self.limits.max_total_exposure_pct / 100.0) - (
            equity * self.current_exposure_pct / 100.0
        )
        size = min(max_size, remaining_exposure)
        if size <= 0:
            plan.mark_blocked("No remaining exposure headroom under operator limits")
            plan.approvals[self.name] = False
            return plan

        plan.maximum_position_size = size
        notes.append(f"Sized to {size:.2f} using equity={equity} (max_position_pct={self.limits.max_position_pct}%)")
        plan.approvals[self.name] = True
        plan.risk_notes = "; ".join(notes)
        plan.original_reasoning[self.name] = plan.risk_notes
        return plan
