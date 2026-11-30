"""
SKEPTIC – Attempts to reject every proposed setup.
Looks for weak evidence, stale data, poor liquidity, concentrated exposure, hidden assumptions.
A rejected setup cannot continue.
"""

from __future__ import annotations
from core.trade_plan import TradePlan, PlanStatus


class Skeptic:
    def __init__(self, max_data_age_seconds: int = 300):
        self.name = "SKEPTIC"
        self.max_data_age_seconds = max_data_age_seconds

    def attempt_reject(self, plan: TradePlan) -> TradePlan:
        reasons = []

        if plan.data_age_seconds > self.max_data_age_seconds:
            reasons.append(f"Stale data: age {plan.data_age_seconds}s > limit {self.max_data_age_seconds}s")

        if not plan.source_links:
            reasons.append("No source links provided – unverifiable")

        if "SIMULATED" in plan.reason_opportunity_may_exist or plan.original_reasoning.get("ANALYST", "").startswith("Investigated"):
            # In pure sim we still force a review
            reasons.append("Simulation mode: evidence is synthetic and cannot be independently verified")

        if not plan.is_complete():
            reasons.append("Trade plan incomplete – missing required fields")

        # In a real system: check liquidity, order book depth, correlated exposure, etc.
        # Here we demonstrate the rejection path.

        plan.original_reasoning[self.name] = (
            "Reviewed for weak evidence, stale data, missing sources, and unverifiable assumptions. "
            + ("; ".join(reasons) if reasons else "No hard rejection criteria met in this pass.")
        )

        if reasons:
            plan.status = PlanStatus.REJECTED
            plan.rejection_reasons.extend(reasons)
            plan.approvals[self.name] = False
        else:
            plan.approvals[self.name] = True

        return plan
