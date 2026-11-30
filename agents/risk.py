"""
RISK – Calculates position size from equity + operator limits.
May reduce or block. May NEVER increase size.
Enforces max position, daily loss, exposure, drawdown.
"""

from __future__ import annotations
from typing import Optional
from core.trade_plan import TradePlan, PlanStatus
from config.operator_limits import OperatorLimits


class Risk:
    def __init__(self, limits: OperatorLimits):
        self.name = "RISK"
        self.limits = limits
        self.daily_pnl_pct: float = 0.0          # would be live
        self.current_drawdown_pct: float = 0.0   # would be live
        self.current_exposure_pct: float = 0.0

    def check(self, plan: TradePlan) -> TradePlan:
        notes = []

        # Kill switch checks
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

        # Equity required for sizing
        if self.limits.account_equity is None:
            plan.mark_blocked("MISSING: account_equity – cannot calculate position size")
            plan.approvals[self.name] = False
            plan.risk_notes = "Blocked: no account equity supplied by operator"
            plan.original_reasoning[self.name] = plan.risk_notes
            return plan

        # Position sizing (never increase beyond max)
        max_size = self.limits.account_equity * (self.limits.max_position_pct / 100.0)
        # In real system: also check remaining exposure headroom
        remaining_exposure = self.limits.account_equity * (self.limits.max_total_exposure_pct / 100.0) - (
            self.limits.account_equity * self.current_exposure_pct / 100.0
        )
        size = min(max_size, remaining_exposure)
        if size <= 0:
            plan.mark_blocked("No remaining exposure headroom under operator limits")
            plan.approvals[self.name] = False
            return plan

        plan.maximum_position_size = size
        notes.append(f"Sized to {size:.2f} (max_position_pct={self.limits.max_position_pct}%)")
        plan.approvals[self.name] = True
        plan.risk_notes = "; ".join(notes)
        plan.original_reasoning[self.name] = plan.risk_notes
        return plan
