"""
Abstract broker interface.
Concrete brokers must never invent fills. If credentials or connectivity are missing they must fail clearly.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime, timezone


@dataclass
class OrderRequest:
    asset: str
    market: str
    side: str
    quantity: float
    order_type: str = "market"
    limit_price: Optional[float] = None
    client_order_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OrderResult:
    success: bool
    order_id: Optional[str] = None
    filled_quantity: float = 0.0
    average_price: Optional[float] = None
    status: str = "rejected"
    message: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    is_simulated: bool = True


class Broker(ABC):
    @abstractmethod
    def place_order(self, request: OrderRequest) -> OrderResult:
        ...

    @abstractmethod
    def get_account_equity(self) -> Optional[float]:
        ...
