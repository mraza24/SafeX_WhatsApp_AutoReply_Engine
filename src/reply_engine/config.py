"""Central configuration for the Automated Reply Engine.

Single place to tune paths, thresholds, and feature flags so no other
module hard-codes these values.
"""
from __future__ import annotations

from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"

RAW_FAQ_PATH = DATA_DIR / "raw" / "safex_faq.csv"
PROCESSED_FAQ_PATH = DATA_DIR / "processed" / "faq_cleaned.csv"
QUERY_LOG_PATH = DATA_DIR / "logs" / "query_logs.csv"

# --------------------------------------------------------------------------
# Matching behavior
# --------------------------------------------------------------------------
# Global/default threshold, used by matchers that don't define their own
# (e.g. KeywordMatcher) and as the final fallback comparison in the engine.
#
# Value chosen via a threshold sweep over data/eval/labeled_queries.csv
# (see notebooks/02_evaluation.ipynb): 0.25 gives the best F1 (0.9524)
# for both matchers while producing zero false positives — the engine
# abstains (falls back) rather than ever confidently returning a wrong
# FAQ, which matters more for a support bot than maximizing recall.
CONFIDENCE_THRESHOLD = 0.25

# TF-IDF cosine-similarity scores happen to land on the same 0-1 scale
# as keyword coverage for this FAQ set, and the sweep found the same
# optimal cutoff — but it is kept as its own constant since the two
# matchers' scores are not guaranteed to stay comparable as the FAQ set
# grows, and each matcher may need independent retuning later.
TFIDF_CONFIDENCE_THRESHOLD = 0.25

TOP_K_CANDIDATES = 3

FALLBACK_REPLY = (
    "I'm sorry, I couldn't find a confident answer to that in the SafeX FAQ. "
    "Could you rephrase, or would you like me to connect you with a support agent?"
)

# --------------------------------------------------------------------------
# Feature flags (wired up from Phase 5 onward — safe to leave off)
# --------------------------------------------------------------------------
USE_GEMINI_FALLBACK = False
USE_SENTENCE_TRANSFORMER = False
