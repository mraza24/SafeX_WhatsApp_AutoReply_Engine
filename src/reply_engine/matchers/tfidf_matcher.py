"""TF-IDF cosine-similarity matcher.

Catches paraphrases and synonyms that pure keyword overlap misses, while
remaining fully local (no external API, no extra model download) and
still explainable via cosine similarity scores.
"""
from __future__ import annotations

from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..config import TFIDF_CONFIDENCE_THRESHOLD
from ..knowledge_base import KnowledgeBase
from ..preprocessing import preprocess
from ..schemas import MatchCandidate
from .base import BaseMatcher


class TfidfMatcher(BaseMatcher):
    """Vectorizes FAQ questions/keywords and ranks by cosine similarity."""

    name = "tfidf"

    def __init__(
        self,
        knowledge_base: KnowledgeBase,
        threshold: float = TFIDF_CONFIDENCE_THRESHOLD,
    ):
        super().__init__(knowledge_base, threshold=threshold)
        self._vectorizer = TfidfVectorizer()
        self._faq_ids: List[str] = []
        self._faq_matrix = self._fit()

    def _fit(self):
        """Build the TF-IDF matrix from each FAQ's question + keywords."""
        corpus: List[str] = []
        for entry in self.knowledge_base.all():
            self._faq_ids.append(entry.faq_id)
            source_text = f"{entry.question} {' '.join(entry.keywords)}"
            corpus.append(preprocess(source_text))

        if not corpus:
            return None
        return self._vectorizer.fit_transform(corpus)

    def match(self, processed_text: str, top_k: int = 3) -> List[MatchCandidate]:
        if self._faq_matrix is None or not processed_text.strip():
            return []

        query_vector = self._vectorizer.transform([processed_text])
        similarities = cosine_similarity(query_vector, self._faq_matrix)[0]

        scored: List[MatchCandidate] = []
        for index, score in enumerate(similarities):
            if score <= 0:
                continue
            faq_id = self._faq_ids[index]
            entry = self.knowledge_base.get_by_id(faq_id)
            question = entry.question if entry else ""
            scored.append(
                MatchCandidate(
                    faq_id=faq_id,
                    question=question,
                    score=round(float(score), 4),
                    method=self.name,
                )
            )

        scored.sort(key=lambda c: c.score, reverse=True)
        return scored[:top_k]
