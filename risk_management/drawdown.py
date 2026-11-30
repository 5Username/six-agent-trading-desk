"""
Drawdown tracking and tiered response.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List


@dataclass
class DrawdownState:
    high_water_mark: float
    current_equity: float
    drawdown_pct: float
    tier: str
    consecutive_losses: int = 0
    notes: List[str] = field(default_factory=list)


class DrawdownManager:
    def __init__(
        self,
        reduce_pct: float = 5.0,
        halt_pct: float = 10.0,
    ):
        self.reduce_pct = reduce_pct
        self.halt_pct = halt_pct
        self.high_water_mark: float = 0.0
        self.consecutive_losses: int = 0

    def update(self, current_equity: float, trade_won: bool | None = None) -> DrawdownState:
        if current_equity > self.high_water_mark:
            self.high_water_mark = current_equity

        if self.high_water_mark <= 0:
            dd = 0.0
        else:
            dd = max(0.0, (self.high_water_mark - current_equity) / self.high_water_mark * 100.0)

        if trade_won is True:
            self.consecutive_losses = 0
        elif trade_won is False:
            self.consecutive_losses += 1

        if dd >= self.halt_pct:
            tier = "halt"
        elif dd >= self.reduce_pct:
            tier = "reduce"
        else:
            tier = "normal"

        notes = []
        if tier != "normal":
            notes.append(f"drawdown {dd:.2f}% → tier={tier}")

        return DrawdownState(
            high_water_mark=self.high_water_mark,
            current_equity=current_equity,
            drawdown_pct=dd,
            tier=tier,
            consecutive_losses=self.consecutive_losses,
            notes=notes,
        )
