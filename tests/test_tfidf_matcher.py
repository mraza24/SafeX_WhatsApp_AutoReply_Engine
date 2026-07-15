"""Tests for TfidfMatcher scoring behavior."""
from __future__ import annotations

from reply_engine.knowledge_base import KnowledgeBase
from reply_engine.matchers import TfidfMatcher
from reply_engine.preprocessing import preprocess


def test_paraphrased_query_still_matches(knowledge_base: KnowledgeBase) -> None:
    """TF-IDF should catch paraphrases that pure keyword overlap misses."""
    matcher = TfidfMatcher(knowledge_base)
    candidates = matcher.match(preprocess("Do you offer any certification once finished?"))
    assert candidates
    assert candidates[0].faq_id == "FAQ_004"


def test_scores_are_normalized(knowledge_base: KnowledgeBase) -> None:
    matcher = TfidfMatcher(knowledge_base)
    candidates = matcher.match(preprocess("mentor guidance"))
    assert all(0.0 <= c.score <= 1.0 for c in candidates)


def test_empty_query_returns_no_candidates(knowledge_base: KnowledgeBase) -> None:
    matcher = TfidfMatcher(knowledge_base)
    assert matcher.match("") == []


def test_gibberish_returns_no_candidates(knowledge_base: KnowledgeBase) -> None:
    matcher = TfidfMatcher(knowledge_base)
    candidates = matcher.match(preprocess("zzxxqq nonword blorptastic"))
    assert candidates == []


def test_respects_top_k(knowledge_base: KnowledgeBase) -> None:
    matcher = TfidfMatcher(knowledge_base)
    candidates = matcher.match(preprocess("internship project mentor support fee"), top_k=2)
    assert len(candidates) <= 2
