"""
Trade Plan schema – every field is required or the plan is BLOCKED.
"""

from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional, Dict, Any
import json


class PlanStatus(str, Enum):
    DRAFT = "DRAFT"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    BLOCKED = "BLOCKED"
    EXECUTED_SIM = "EXECUTED_SIM"   # simulation only
    KILL_SWITCH = "KILL_SWITCH"


@dataclass
class TradePlan:
    asset: str
    market: str
    timestamp: str                          # ISO UTC
    data_age_seconds: float
    source_links: List[str]
    reason_opportunity_may_exist: str
    entry_condition: str
    invalidation: str
    exit_condition: str
    maximum_position_size: float            # absolute or % – Risk sets this
    expected_fees_and_slippage: str
    known_evidence_against: str
    required_approvals: List[str] = field(default_factory=lambda: ["ANALYST", "SKEPTIC", "RISK"])
    status: PlanStatus = PlanStatus.DRAFT
    rejection_reasons: List[str] = field(default_factory=list)
    approvals: Dict[str, bool] = field(default_factory=dict)
    risk_notes: str = ""
    original_reasoning: Dict[str, str] = field(default_factory=dict)  # preserved forever

    def mark_blocked(self, reason: str) -> None:
        self.status = PlanStatus.BLOCKED
        self.rejection_reasons.append(reason)

    def is_complete(self) -> bool:
        required = [
            self.asset, self.market, self.timestamp, self.source_links,
            self.reason_opportunity_may_exist, self.entry_condition,
            self.invalidation, self.exit_condition,
            self.expected_fees_and_slippage, self.known_evidence_against
        ]
        return all(bool(x) for x in required) and self.maximum_position_size is not None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["status"] = self.status.value
        return d

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    @staticmethod
    def now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()
