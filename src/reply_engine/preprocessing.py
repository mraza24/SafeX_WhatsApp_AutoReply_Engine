"""Text preprocessing utilities shared by all matchers.

Uses spaCy for lemmatization when the ``en_core_web_sm`` model is
installed, and transparently falls back to a lightweight regex-based
tokenizer otherwise so the engine never hard-fails on a missing model.
"""
from __future__ import annotations

import re
from functools import lru_cache
from typing import List

_FALLBACK_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us",
    "them", "my", "your", "his", "its", "our", "their", "this", "that",
    "these", "those", "and", "or", "but", "if", "then", "so", "to", "of",
    "in", "on", "at", "for", "with", "about", "as", "by", "do", "does",
    "did", "can", "could", "will", "would", "should", "what", "how",
    "when", "where", "why", "who", "which", "please", "hi", "hello",
}

_TOKEN_PATTERN = re.compile(r"[a-zA-Z]+")


@lru_cache(maxsize=1)
def _load_spacy_model():
    """Load the spaCy English model once; return None if unavailable."""
    try:
        import spacy

        return spacy.load("en_core_web_sm")
    except Exception:
        return None


def clean_text(text: str) -> str:
    """Lowercase and strip non-alphanumeric characters, collapsing whitespace."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text: str) -> List[str]:
    """Tokenize and lemmatize ``text``.

    Uses spaCy (lemmas, stopword removal) when available, otherwise falls
    back to a regex tokenizer plus a small built-in stopword list.
    """
    nlp = _load_spacy_model()
    if nlp is not None:
        doc = nlp(text.lower())
        return [token.lemma_ for token in doc if token.is_alpha and not token.is_stop]

    cleaned = clean_text(text)
    tokens = _TOKEN_PATTERN.findall(cleaned)
    return [t for t in tokens if t not in _FALLBACK_STOPWORDS]


def preprocess(text: str) -> str:
    """Return a normalized, space-joined token string ready for matching."""
    return " ".join(tokenize(text))
