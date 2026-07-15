"""Tests for KnowledgeBase loading and validation."""
from __future__ import annotations

from pathlib import Path

import pytest

from reply_engine.knowledge_base import FAQEntry, KnowledgeBase


def test_loads_all_entries(knowledge_base: KnowledgeBase) -> None:
    assert len(knowledge_base) == 15
    assert all(isinstance(entry, FAQEntry) for entry in knowledge_base.all())


def test_get_by_id_returns_correct_entry(knowledge_base: KnowledgeBase) -> None:
    entry = knowledge_base.get_by_id("FAQ_001")
    assert entry is not None
    assert "SafeX Solutions" in entry.answer


def test_get_by_id_returns_none_for_unknown_id(knowledge_base: KnowledgeBase) -> None:
    assert knowledge_base.get_by_id("FAQ_999") is None


def test_missing_file_raises(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.csv"
    with pytest.raises(FileNotFoundError):
        KnowledgeBase(missing)


def test_missing_required_column_raises(tmp_path: Path) -> None:
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("faq_id,question,answer\nFAQ_1,Q?,A.\n", encoding="utf-8")
    with pytest.raises(ValueError):
        KnowledgeBase(bad_csv)


def test_keywords_parsed_as_list(tmp_path: Path) -> None:
    csv_path = tmp_path / "mini.csv"
    csv_path.write_text(
        "faq_id,question,answer,category,keywords\n"
        "FAQ_1,Test question?,Test answer.,General,alpha|beta|gamma\n",
        encoding="utf-8",
    )
    kb = KnowledgeBase(csv_path)
    entry = kb.get_by_id("FAQ_1")
    assert entry is not None
    assert entry.keywords == ["alpha", "beta", "gamma"]
