"""Dependency-injection providers for the FastAPI layer.

Building a ReplyEngine fits a TF-IDF vectorizer over the FAQ corpus, so
it should not be recreated on every request. ``get_engine`` is cached
as a process-wide singleton and wired into routes via FastAPI's
``Depends`` — this is what lets a WhatsApp channel handler, a future
AI-agent tool wrapper, or a test client all share one warm engine
instance instead of each managing their own.
"""
from __future__ import annotations

from functools import lru_cache

from reply_engine import ReplyEngine, build_default_engine


@lru_cache(maxsize=1)
def get_engine() -> ReplyEngine:
    """Return the singleton ReplyEngine, building it on first use."""
    return build_default_engine()
