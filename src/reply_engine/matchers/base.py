"""Abstract interface every matching strategy must implement.

New strategies (TF-IDF, embeddings, Gemini) plug in by subclassing
``BaseMatcher`` — nothing else in the engine needs to change.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from ..knowledge_base import KnowledgeBase
from ..schemas import MatchCandidate


class BaseMatcher(ABC):
    """Common contract for all matchers (keyword, TF-IDF, embeddings, LLM...).

    ``threshold`` is optional per-matcher: different strategies produce
    scores on different scales (keyword overlap vs. cosine similarity),
    so each matcher may define its own confidence cutoff. When left as
    None, the engine falls back to its own global threshold.
    """

    name: str = "base"

    def __init__(self, knowledge_base: KnowledgeBase, threshold: Optional[float] = None):
        self.knowledge_base = knowledge_base
        self.threshold = threshold

    @abstractmethod
    def match(self, processed_text: str, top_k: int = 3) -> List[MatchCandidate]:
        """Return candidates ranked by descending confidence score (0-1)."""
        raise NotImplementedError
