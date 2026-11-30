"""
Pre-trade risk validator.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional
from config.operator_limits import OperatorLimits


@dataclass
class ValidationResult:
    approved: bool
    reasons: List[str] = field(default_factory=list)
    adjusted_size: Optional[float] = None


class PreTradeValidator:
    def __init__(self, limits: OperatorLimits):
        self.limits = limits

    def validate(
        self,
        proposed_notional: float,
        current_exposure_pct: float = 0.0,
        current_heat_pct: float = 0.0,
        max_heat_pct: float = 6.0,
    ) -> ValidationResult:
        reasons = []
        equity = self.limits.account_equity

        if equity is None or equity <= 0:
            return ValidationResult(False, ["MISSING account_equity"])

        if proposed_notional <= 0:
            return ValidationResult(False, ["proposed_notional must be positive"])

        pos_pct = (proposed_notional / equity) * 100.0
        if pos_pct > self.limits.max_position_pct:
            reasons.append(
                f"position {pos_pct:.2f}% exceeds max_position_pct {self.limits.max_position_pct}%"
            )

        new_exposure = current_exposure_pct + pos_pct
        if new_exposure > self.limits.max_total_exposure_pct:
            reasons.append(
                f"new exposure {new_exposure:.2f}% exceeds max_total_exposure_pct "
                f"{self.limits.max_total_exposure_pct}%"
            )

        if current_heat_pct + (proposed_notional / equity * 100.0) > max_heat_pct:
            reasons.append(f"portfolio heat would exceed {max_heat_pct}%")

        if reasons:
            room_pct = max(0.0, self.limits.max_position_pct - current_exposure_pct)
            room_pct = min(room_pct, self.limits.max_position_pct)
            adjusted = equity * (room_pct / 100.0)
            return ValidationResult(False, reasons, adjusted_size=adjusted if adjusted > 0 else None)

        return ValidationResult(True, ["pre-trade checks passed"])
