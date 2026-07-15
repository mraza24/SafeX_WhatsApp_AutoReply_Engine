"""CSV audit logging for Reply Engine interactions.

Kept separate from ``engine.py`` and named ``logging_utils`` (not
``logging``) so it never shadows the standard library module.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Union

from .config import QUERY_LOG_PATH
from .schemas import EngineResponse


class QueryLogger:
    """Appends one row per ``ReplyEngine.get_reply`` call to a CSV file."""

    FIELDNAMES = [
        "timestamp",
        "message",
        "matched_faq_id",
        "matcher_used",
        "confidence",
        "response",
        "fallback",
    ]

    def __init__(self, log_path: Union[Path, str] = QUERY_LOG_PATH):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.log_path.exists():
            with self.log_path.open("w", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=self.FIELDNAMES).writeheader()

    def log(self, message: str, response: EngineResponse) -> None:
        """Append a single logged interaction."""
        with self.log_path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writerow(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "message": message,
                    "matched_faq_id": response.matched_faq_id or "",
                    "matcher_used": response.method_used,
                    "confidence": response.confidence,
                    "response": response.reply,
                    "fallback": not response.matched,
                }
            )
