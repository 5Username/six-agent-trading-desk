"""
SKEPTIC – Attempts to reject every proposed setup.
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

        source_joined = " ".join(plan.source_links).lower()
        is_operator_supplied = "operator" in source_joined or "manual" in source_joined
        if ("SIMULATED" in plan.reason_opportunity_may_exist) and not is_operator_supplied:
            reasons.append("Simulation mode: evidence is synthetic and cannot be independently verified")

        if not plan.is_complete():
            reasons.append("Trade plan incomplete – missing required fields")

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
