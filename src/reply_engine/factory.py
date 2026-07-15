"""Factory for constructing a ready-to-use ReplyEngine.

Centralizes matcher wiring in one place so the CLI demo, the future API
layer, tests, and notebooks all build the same engine instead of each
duplicating the setup.
"""
from __future__ import annotations

from pathlib import Path
from typing import Union

from .config import RAW_FAQ_PATH
from .engine import ReplyEngine
from .knowledge_base import KnowledgeBase
from .logging_utils import QueryLogger
from .matchers import KeywordMatcher, TfidfMatcher


def build_default_engine(
    csv_path: Union[Path, str] = RAW_FAQ_PATH,
    enable_logging: bool = True,
) -> ReplyEngine:
    """Build the standard engine: KeywordMatcher first, TfidfMatcher second.

    Keyword matching is tried first because it is cheap and highly
    precise on exact/near-exact phrasing; TF-IDF is tried next to catch
    paraphrases the keyword layer misses.
    """
    knowledge_base = KnowledgeBase(csv_path)
    matchers = [KeywordMatcher(knowledge_base), TfidfMatcher(knowledge_base)]
    logger = QueryLogger() if enable_logging else None
    return ReplyEngine(knowledge_base=knowledge_base, matchers=matchers, logger=logger)
