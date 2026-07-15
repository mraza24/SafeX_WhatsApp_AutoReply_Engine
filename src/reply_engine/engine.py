"""Orchestrates preprocessing, matching, and fallback decisions.

This is the single public entry point the rest of the team integrates
against: ``ReplyEngine.get_reply(message) -> EngineResponse``.
"""
from __future__ import annotations

from typing import List, Optional

from .config import CONFIDENCE_THRESHOLD, FALLBACK_REPLY, TOP_K_CANDIDATES
from .knowledge_base import KnowledgeBase
from .logging_utils import QueryLogger
from .matchers.base import BaseMatcher
from .preprocessing import preprocess
from .schemas import EngineResponse, MatchCandidate


class ReplyEngine:
    """Message in, structured FAQ reply out.

    Runs one or more matchers in priority order (Strategy Pattern) and
    returns the first candidate whose confidence clears its threshold.
    Never fabricates an answer — falls back to a safe "I don't know"
    reply instead. Adding a matcher (e.g. TF-IDF, embeddings, an LLM
    fallback) never requires changing this class's public API.
    """

    def __init__(
        self,
        knowledge_base: KnowledgeBase,
        matchers: List[BaseMatcher],
        threshold: float = CONFIDENCE_THRESHOLD,
        top_k: int = TOP_K_CANDIDATES,
        logger: Optional[QueryLogger] = None,
    ):
        if not matchers:
            raise ValueError("ReplyEngine requires at least one matcher")
        self.knowledge_base = knowledge_base
        self.matchers = matchers
        self.threshold = threshold
        self.top_k = top_k
        self.logger = logger

    def get_reply(self, message: str) -> EngineResponse:
        """Return the best FAQ answer for ``message``, or a fallback reply."""
        processed = preprocess(message)
        all_candidates: List[MatchCandidate] = []
        response: Optional[EngineResponse] = None

        for matcher in self.matchers:
            candidates = matcher.match(processed, top_k=self.top_k)
            all_candidates.extend(candidates)
            effective_threshold = (
                matcher.threshold if matcher.threshold is not None else self.threshold
            )
            if candidates and candidates[0].score >= effective_threshold:
                response = self._build_response(candidates[0], all_candidates)
                break

        if response is None and all_candidates:
            all_candidates.sort(key=lambda c: c.score, reverse=True)
            best = all_candidates[0]
            if best.score >= self.threshold:
                response = self._build_response(best, all_candidates)

        if response is None:
            response = EngineResponse(
                reply=FALLBACK_REPLY,
                matched=False,
                matched_faq_id=None,
                confidence=all_candidates[0].score if all_candidates else 0.0,
                method_used="none",
                candidates=sorted(all_candidates, key=lambda c: c.score, reverse=True)[
                    : self.top_k
                ],
            )

        if self.logger is not None:
            self.logger.log(message, response)

        return response

    def _build_response(
        self, best: MatchCandidate, all_candidates: List[MatchCandidate]
    ) -> EngineResponse:
        entry = self.knowledge_base.get_by_id(best.faq_id)
        answer = entry.answer if entry else FALLBACK_REPLY
        return EngineResponse(
            reply=answer,
            matched=True,
            matched_faq_id=best.faq_id,
            confidence=best.score,
            method_used=best.method,
            candidates=sorted(all_candidates, key=lambda c: c.score, reverse=True)[
                : self.top_k
            ],
        )
