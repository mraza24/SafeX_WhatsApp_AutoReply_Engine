"""Evaluation utilities for comparing matcher strategies.

Deliberately kept separate from ``engine.py`` / ``matchers/`` — the core
Reply Engine has zero dependency on this module. It exists purely to
score matchers against a labeled query set and is used by the
evaluation notebook and (optionally) ad-hoc scripts.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional, Union

import pandas as pd

from .matchers.base import BaseMatcher
from .preprocessing import preprocess

DEFAULT_EVAL_PATH = Path(__file__).resolve().parents[2] / "data" / "eval" / "labeled_queries.csv"

#: Sentinel used in the labeled dataset for queries that should NOT match
#: any FAQ (i.e. the engine is expected to fall back).
NO_MATCH_LABEL = "NONE"


@dataclass
class EvaluationResult:
    """Metrics for a single matcher evaluated at a single threshold."""

    matcher_name: str
    threshold: float
    total: int
    correct: int
    true_positives: int
    false_positives: int
    false_negatives: int
    accuracy: float
    precision: float
    recall: float
    f1: float


def load_labeled_queries(csv_path: Union[Path, str] = DEFAULT_EVAL_PATH) -> pd.DataFrame:
    """Load the labeled evaluation set (columns: query, expected_faq_id)."""
    df = pd.read_csv(csv_path)
    required = {"query", "expected_faq_id"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Evaluation dataset missing columns: {missing}")
    return df


def evaluate_matcher(
    matcher: BaseMatcher,
    labeled_queries: pd.DataFrame,
    threshold: float,
) -> EvaluationResult:
    """Score a single matcher against a labeled query set at ``threshold``.

    For each row, the matcher's top-1 candidate is treated as its
    prediction only if its score clears ``threshold``; otherwise the
    prediction is "no match" (abstain). A row is:

    - a true positive: predicted faq_id equals a real expected faq_id
    - a false positive: predicted something wrong, or predicted
      something when ``NONE`` was expected (hallucinated a match)
    - a false negative: abstained when a real FAQ was expected
    - correct: true positive, OR correctly abstained on a ``NONE`` row
    """
    tp = fp = fn = correct = 0
    total = len(labeled_queries)

    for _, row in labeled_queries.iterrows():
        query = str(row["query"])
        expected = str(row["expected_faq_id"])
        candidates = matcher.match(preprocess(query), top_k=1)

        predicted: Optional[str] = None
        if candidates and candidates[0].score >= threshold:
            predicted = candidates[0].faq_id

        if expected == NO_MATCH_LABEL:
            if predicted is None:
                correct += 1
            else:
                fp += 1
        elif predicted == expected:
            correct += 1
            tp += 1
        elif predicted is None:
            fn += 1
        else:
            fp += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    accuracy = correct / total if total else 0.0

    return EvaluationResult(
        matcher_name=matcher.name,
        threshold=threshold,
        total=total,
        correct=correct,
        true_positives=tp,
        false_positives=fp,
        false_negatives=fn,
        accuracy=round(accuracy, 4),
        precision=round(precision, 4),
        recall=round(recall, 4),
        f1=round(f1, 4),
    )


def compare_matchers(
    matchers: List[BaseMatcher],
    thresholds: List[float],
    labeled_queries: pd.DataFrame,
) -> pd.DataFrame:
    """Evaluate each matcher at each threshold and return a results table."""
    rows = [
        asdict(evaluate_matcher(matcher, labeled_queries, threshold))
        for matcher in matchers
        for threshold in thresholds
    ]
    return pd.DataFrame(rows)
