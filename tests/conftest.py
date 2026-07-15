"""Shared pytest fixtures for the Reply Engine test suite."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
for path in (SRC_DIR, ROOT_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import pytest  # noqa: E402

from reply_engine.knowledge_base import KnowledgeBase  # noqa: E402


@pytest.fixture(scope="session")
def knowledge_base() -> KnowledgeBase:
    """The real SafeX FAQ dataset, loaded once per test session."""
    return KnowledgeBase()
