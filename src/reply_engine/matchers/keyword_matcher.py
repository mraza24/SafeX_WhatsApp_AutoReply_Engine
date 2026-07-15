"""Rule-based keyword-overlap matcher.

Fast, fully explainable first-pass matcher: scores each FAQ by what
fraction of the incoming message's (preprocessed) tokens are covered by
that FAQ's curated keyword set.
"""
from __future__ import annotations

from typing import List

from ..schemas import MatchCandidate
from .base import BaseMatcher


class KeywordMatcher(BaseMatcher):
    """Scores FAQs by query-token coverage against curated keyword sets."""

    name = "keyword"

    def match(self, processed_text: str, top_k: int = 3) -> List[MatchCandidate]:
        query_tokens = processed_text.split()
        if not query_tokens:
            return []
        query_token_set = set(query_tokens)

        scored: List[MatchCandidate] = []
        for entry in self.knowledge_base.all():
            if not entry.keywords:
                continue
            keyword_set = set(entry.keywords)
            overlap = query_token_set & keyword_set
            if not overlap:
                continue

            score = len(overlap) / len(query_token_set)
            scored.append(
                MatchCandidate(
                    faq_id=entry.faq_id,
                    question=entry.question,
                    score=round(min(score, 1.0), 4),
                    method=self.name,
                )
            )

        scored.sort(key=lambda c: c.score, reverse=True)
        return scored[:top_k]
