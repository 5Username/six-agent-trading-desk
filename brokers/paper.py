"""
Paper (simulated) broker.
Records intended orders but never sends them to a real exchange.
"""

from __future__ import annotations
from typing import Optional, List
from .base import Broker, OrderRequest, OrderResult
import uuid


class PaperBroker(Broker):
    def __init__(self, starting_equity: Optional[float] = None):
        self.name = "PAPER_BROKER"
        self.starting_equity = starting_equity
        self.orders: List[OrderResult] = []

    def place_order(self, request: OrderRequest) -> OrderResult:
        result = OrderResult(
            success=True,
            order_id=f"PAPER-{uuid.uuid4().hex[:12]}",
            filled_quantity=0.0,
            average_price=None,
            status="accepted_paper",
            message=(
                f"PAPER: order recorded for {request.side} {request.quantity} {request.asset} "
                f"but NOT sent to any exchange. is_simulated=True"
            ),
            is_simulated=True,
        )
        self.orders.append(result)
        return result

    def get_account_equity(self) -> Optional[float]:
        return self.starting_equity
