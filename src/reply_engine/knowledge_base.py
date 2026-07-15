"""Loads and provides access to the SafeX FAQ knowledge base.

The knowledge base is a swappable data source (CSV today, could become a
database or vector store later) — matchers only ever talk to this class,
never to the file on disk directly.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Union

import pandas as pd

from .config import RAW_FAQ_PATH

REQUIRED_COLUMNS = {"faq_id", "question", "answer", "category", "keywords"}


@dataclass(frozen=True)
class FAQEntry:
    """A single SafeX FAQ record."""

    faq_id: str
    question: str
    answer: str
    category: str
    keywords: List[str] = field(default_factory=list)


class KnowledgeBase:
    """In-memory FAQ store loaded from a CSV file."""

    def __init__(self, csv_path: Union[Path, str] = RAW_FAQ_PATH):
        self.csv_path = Path(csv_path)
        self.entries: List[FAQEntry] = self._load(self.csv_path)

    @staticmethod
    def _load(csv_path: Path) -> List[FAQEntry]:
        if not csv_path.exists():
            raise FileNotFoundError(f"FAQ dataset not found at {csv_path}")

        df = pd.read_csv(csv_path)
        missing = REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"FAQ dataset is missing required columns: {missing}")

        df = df.fillna("")
        entries: List[FAQEntry] = []
        for _, row in df.iterrows():
            keywords = [
                kw.strip().lower()
                for kw in str(row["keywords"]).split("|")
                if kw.strip()
            ]
            entries.append(
                FAQEntry(
                    faq_id=str(row["faq_id"]),
                    question=str(row["question"]),
                    answer=str(row["answer"]),
                    category=str(row["category"]),
                    keywords=keywords,
                )
            )
        return entries

    def all(self) -> List[FAQEntry]:
        """Return every FAQ entry."""
        return self.entries

    def get_by_id(self, faq_id: str) -> Optional[FAQEntry]:
        """Look up a single FAQ entry by its id, or None if not found."""
        return next((e for e in self.entries if e.faq_id == faq_id), None)

    def __len__(self) -> int:
        return len(self.entries)
