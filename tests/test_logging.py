"""Tests for QueryLogger CSV audit logging."""
from __future__ import annotations

import csv
from pathlib import Path

from reply_engine.engine import ReplyEngine
from reply_engine.knowledge_base import KnowledgeBase
from reply_engine.logging_utils import QueryLogger
from reply_engine.matchers import KeywordMatcher


def test_logger_creates_file_with_header(tmp_path: Path) -> None:
    log_path = tmp_path / "logs" / "query_logs.csv"
    QueryLogger(log_path)

    assert log_path.exists()
    with log_path.open(encoding="utf-8") as f:
        header = next(csv.reader(f))
    assert header == QueryLogger.FIELDNAMES


def test_logger_does_not_overwrite_existing_file(tmp_path: Path) -> None:
    log_path = tmp_path / "query_logs.csv"
    QueryLogger(log_path)
    with log_path.open("a", newline="", encoding="utf-8") as f:
        f.write("dummy,row,data,here,0.1,reply,False\n")

    QueryLogger(log_path)  # re-instantiate; should not truncate

    with log_path.open(encoding="utf-8") as f:
        lines = f.readlines()
    assert len(lines) == 2


def test_engine_writes_one_row_per_query(
    tmp_path: Path, knowledge_base: KnowledgeBase
) -> None:
    log_path = tmp_path / "query_logs.csv"
    logger = QueryLogger(log_path)
    engine = ReplyEngine(knowledge_base, [KeywordMatcher(knowledge_base)], logger=logger)

    engine.get_reply("What is SafeX Solutions?")
    engine.get_reply("zzxxqq blorptastic nonword")

    with log_path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 2
    assert rows[0]["matched_faq_id"] == "FAQ_001"
    assert rows[0]["fallback"] == "False"
    assert rows[1]["fallback"] == "True"


def test_engine_without_logger_does_not_error(knowledge_base: KnowledgeBase) -> None:
    engine = ReplyEngine(knowledge_base, [KeywordMatcher(knowledge_base)])
    response = engine.get_reply("What is SafeX Solutions?")
    assert response.matched is True
