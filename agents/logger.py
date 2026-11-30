"""
LOGGER – Records every step. Preserves original reasoning.
No agent may rewrite history after the outcome.
"""

from __future__ import annotations
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
from core.trade_plan import TradePlan


class Logger:
    def __init__(self, log_dir: str = "logs"):
        self.name = "LOGGER"
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.session_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.entries: List[Dict[str, Any]] = []

    def record(self, event: str, plan: TradePlan | None = None, extra: Dict[str, Any] | None = None) -> None:
        entry = {
            "session_id": self.session_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "agent": self.name,
            "extra": extra or {},
        }
        if plan is not None:
            entry["plan"] = plan.to_dict()
            # Preserve original reasoning immutably
            entry["original_reasoning_snapshot"] = dict(plan.original_reasoning)
        self.entries.append(entry)

        # Persist immediately (best-effort)
        try:
            log_file = self.log_dir / f"session_{self.session_id}.jsonl"
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, default=str) + "\n")
        except OSError as e:
            print(f"[{self.name}] Warning: could not write log file ({e}). Entry kept in memory.")

    def summary(self) -> str:
        lines = [f"=== LOGGER SESSION {self.session_id} ==="]
        for e in self.entries:
            lines.append(f"{e['timestamp']} | {e['event']}")
            if "plan" in e:
                p = e["plan"]
                lines.append(f"  Status: {p.get('status')} | Asset: {p.get('asset')} | Size: {p.get('maximum_position_size')}")
                if p.get("rejection_reasons"):
                    lines.append(f"  Rejections: {p['rejection_reasons']}")
        return "\n".join(lines)
