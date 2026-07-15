"""Tests for ReplyEngine orchestration, threshold handling, and fallback."""
from __future__ import annotations

import pytest

from reply_engine.engine import ReplyEngine
from reply_engine.knowledge_base import KnowledgeBase
from reply_engine.matchers import KeywordMatcher, TfidfMatcher


def _build_engine(kb: KnowledgeBase) -> ReplyEngine:
    return ReplyEngine(kb, [KeywordMatcher(kb), TfidfMatcher(kb)])


def test_returns_matched_faq_for_clear_query(knowledge_base: KnowledgeBase) -> None:
    engine = _build_engine(knowledge_base)
    response = engine.get_reply("What is SafeX Solutions?")
    assert response.matched is True
    assert response.matched_faq_id == "FAQ_001"


def test_falls_back_on_gibberish(knowledge_base: KnowledgeBase) -> None:
    engine = _build_engine(knowledge_base)
    response = engine.get_reply("zzxxqq blorptastic nonword")
    assert response.matched is False
    assert response.method_used == "none"
    assert response.matched_faq_id is None


def test_keyword_matcher_takes_priority_when_confident(knowledge_base: KnowledgeBase) -> None:
    engine = _build_engine(knowledge_base)
    response = engine.get_reply("Who is my mentor?")
    assert response.method_used == "keyword"
    assert response.matched_faq_id == "FAQ_012"


def test_falls_through_to_tfidf_for_paraphrase(knowledge_base: KnowledgeBase) -> None:
    """"How are we split into teams?" has zero keyword overlap with FAQ_006
    ("group|groups|team|batch|divide|division") but TF-IDF still finds it
    via the shared root "team" — the exact tiered-fallback behavior the
    architecture is designed around.
    """
    engine = _build_engine(knowledge_base)
    response = engine.get_reply("How are we split into teams?")
    assert response.matched is True
    assert response.matched_faq_id == "FAQ_006"
    assert response.method_used == "tfidf"


def test_requires_at_least_one_matcher(knowledge_base: KnowledgeBase) -> None:
    with pytest.raises(ValueError):
        ReplyEngine(knowledge_base, [])


def test_candidates_list_is_capped_at_top_k(knowledge_base: KnowledgeBase) -> None:
    engine = ReplyEngine(
        knowledge_base, [KeywordMatcher(knowledge_base), TfidfMatcher(knowledge_base)], top_k=2
    )
    response = engine.get_reply("support contact mentor project fee")
    assert len(response.candidates) <= 2
