"""Tests for KeywordMatcher scoring behavior."""
from __future__ import annotations

from reply_engine.knowledge_base import KnowledgeBase
from reply_engine.matchers import KeywordMatcher
from reply_engine.preprocessing import preprocess


def test_exact_keyword_match_scores_high(knowledge_base: KnowledgeBase) -> None:
    matcher = KeywordMatcher(knowledge_base)
    candidates = matcher.match(preprocess("What is SafeX Solutions?"))
    assert candidates
    assert candidates[0].faq_id == "FAQ_001"
    assert candidates[0].score == 1.0


def test_no_overlap_returns_empty(knowledge_base: KnowledgeBase) -> None:
    matcher = KeywordMatcher(knowledge_base)
    candidates = matcher.match(preprocess("asdkj random gibberish xyz"))
    assert candidates == []


def test_candidates_sorted_descending(knowledge_base: KnowledgeBase) -> None:
    matcher = KeywordMatcher(knowledge_base)
    candidates = matcher.match(preprocess("mentor guidance support contact"))
    scores = [c.score for c in candidates]
    assert scores == sorted(scores, reverse=True)


def test_respects_top_k(knowledge_base: KnowledgeBase) -> None:
    matcher = KeywordMatcher(knowledge_base)
    candidates = matcher.match(
        preprocess("support contact mentor project fee"), top_k=2
    )
    assert len(candidates) <= 2


def test_empty_query_returns_empty(knowledge_base: KnowledgeBase) -> None:
    matcher = KeywordMatcher(knowledge_base)
    assert matcher.match("") == []
