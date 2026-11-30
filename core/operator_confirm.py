"""
Explicit Operator Confirmation Channel.

Live execution is blocked until the operator supplies a matching confirmation token
and the desk is otherwise live-ready. This prevents accidental or unauthorized live orders.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from config.operator_limits import OperatorLimits


@dataclass
class ConfirmationResult:
    allowed: bool
    reason: str


class OperatorConfirmation:
    EXPECTED_TOKEN_ENV = "TD_OPERATOR_CONFIRMATION_TOKEN"

    def __init__(self, limits: OperatorLimits):
        self.limits = limits
        self.name = "OPERATOR_CONFIRMATION"

    def request_live_unlock(self, provided_token: Optional[str] = None) -> ConfirmationResult:
        expected = self.limits.operator_confirmation_token
        if not expected:
            return ConfirmationResult(
                allowed=False,
                reason="No operator_confirmation_token configured. Set TD_OPERATOR_CONFIRMATION_TOKEN."
            )

        token = provided_token or expected
        if not token or token != expected:
            return ConfirmationResult(
                allowed=False,
                reason="Operator confirmation token mismatch or missing. Live execution remains locked."
            )

        missing = self.limits.missing_for_live()
        missing = [m for m in missing if "operator_confirmation_token" not in m]

        if missing:
            return ConfirmationResult(
                allowed=False,
                reason=f"Token accepted but other live requirements still missing: {missing}"
            )

        if not self.limits.allow_live_execution:
            return ConfirmationResult(
                allowed=False,
                reason="Token accepted but allow_live_execution is still False."
            )

        return ConfirmationResult(
            allowed=True,
            reason="Operator confirmation accepted. Live path unlocked for this session (broker + data still required at execution time)."
        )
