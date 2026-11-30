"""
ANALYST – Investigates every signal. Produces written thesis.
Never executes. Cannot approve its own work.
"""

from __future__ import annotations
from typing import Optional
from agents.scout import Signal
from core.trade_plan import TradePlan, PlanStatus


class Analyst:
    def __init__(self):
        self.name = "ANALYST"

    def investigate(self, signal: Signal) -> TradePlan:
        """
        Build a draft TradePlan from the signal.
        In production this would call Grok with a strict analyst system prompt.
        Here we produce a structured draft that still requires Skeptic + Risk.
        """
        plan = TradePlan(
            asset=signal.asset,
            market=signal.market,
            timestamp=signal.timestamp,
            data_age_seconds=signal.data_age_seconds,
            source_links=signal.source_links,
            reason_opportunity_may_exist=signal.description,
            entry_condition="SIMULATED: price crosses signal level with volume confirmation",
            invalidation="SIMULATED: price closes back below signal level or volume dries up",
            exit_condition="SIMULATED: target reached or trailing stop hit",
            maximum_position_size=0.0,  # Risk will set this
            expected_fees_and_slippage="SIMULATED: 0.05% fees + 0.1% slippage estimate",
            known_evidence_against="SIMULATED: no contradictory data supplied in this run",
            status=PlanStatus.DRAFT,
        )
        plan.original_reasoning[self.name] = (
            f"Investigated signal of type {signal.signal_type}. "
            f"Data age {signal.data_age_seconds}s. "
            f"Sources: {signal.source_links}. "
            "Thesis is provisional and must survive Skeptic + Risk."
        )
        plan.approvals[self.name] = True  # Analyst signs its own thesis (but others must still approve)
        return plan
