"""TF-IDF weighting with cosine similarity.

Term weighting uses the field-weighted term frequencies produced by the
inverted index:

    tf-idf(term, doc) = tf(term, doc) * idf(term)
    idf(term)         = ln((N + 1) / (df(term) + 1)) + 1

The smoothed IDF keeps a positive weight for terms that appear in every
document and gives rarer terms more influence. Cosine similarity normalises
for document length, so scores are bounded in [0, 1]:

    cos(q, d) = (q · d) / (||q|| * ||d||)

Documents are only ever scored as candidates when they share at least one term
with the query, so scoring rides on the inverted index rather than scanning the
whole collection.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Iterable

from app.search_engine.inverted_index import InvertedIndex


class TfidfModel:
    """Precomputed TF-IDF document vectors with cosine-similarity scoring."""

    def __init__(self, index: InvertedIndex) -> None:
        self.index = index
        self.document_count = index.size
        self.idf_: dict[str, float] = {
            term: math.log((self.document_count + 1) / (df + 1)) + 1
            for term, df in index.df.items()
        }
        self.doc_tfidf: list[dict[str, float]] = [
            {} for _ in range(self.document_count)
        ]
        self.doc_norms: list[float] = [0.0 for _ in range(self.document_count)]
        self._build_vectors()

    def _build_vectors(self) -> None:
        for term, postings in self.index.index.items():
            idf = self.idf_[term]
            for doc_idx, weighted_tf in postings.items():
                self.doc_tfidf[doc_idx][term] = weighted_tf * idf

        self.doc_norms = [
            math.sqrt(sum(weight * weight for weight in vector.values()))
            for vector in self.doc_tfidf
        ]

    def idf(self, term: str) -> float:
        """IDF for a term; unseen terms receive the maximum (smoothed) weight."""
        if term in self.idf_:
            return self.idf_[term]
        if self.document_count == 0:
            return 0.0
        return math.log(self.document_count + 1) + 1

    def document_vector(self, doc_idx: int) -> dict[str, float]:
        return self.doc_tfidf[doc_idx]

    def query_vector(self, tokens: Iterable[str]) -> dict[str, float]:
        """Build a TF-IDF query vector from preprocessed tokens."""
        weights: dict[str, float] = {}
        for term, count in Counter(tokens).items():
            if term in self.idf_:
                weights[term] = count * self.idf_[term]
        return weights

    def score(self, tokens: Iterable[str]) -> list[tuple[int, float]]:
        """Return ``(doc_index, cosine_similarity)`` sorted by relevance desc.

        Only documents with a positive similarity are returned.
        """
        query = self.query_vector(tokens)
        if not query:
            return []

        query_norm = math.sqrt(sum(weight * weight for weight in query.values()))
        if query_norm == 0:
            return []

        dot_products: defaultdict[int, float] = defaultdict(float)
        for term, query_weight in query.items():
            for doc_idx, _weighted_tf in self.index.get_postings(term).items():
                dot_products[doc_idx] += (
                    query_weight * self.doc_tfidf[doc_idx][term]
                )

        results: list[tuple[int, float]] = []
        for doc_idx, dot in dot_products.items():
            norm = self.doc_norms[doc_idx]
            if norm > 0 and dot > 0:
                results.append((doc_idx, dot / (query_norm * norm)))

        results.sort(key=lambda item: (-item[1], item[0]))
        return results


def build_tfidf_model(index: InvertedIndex) -> TfidfModel:
    return TfidfModel(index)
