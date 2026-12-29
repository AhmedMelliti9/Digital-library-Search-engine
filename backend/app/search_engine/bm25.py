"""BM25 relevance scoring.

BM25 ranks documents by summing, over the query terms:

    score(D, Q) = Σ idf(t) * ( tf(t, D) * (k1 + 1) )
                              / ( tf(t, D) + k1 * (1 - b + b * |D| / avgdl) )

with the always-positive, Lucene-style IDF:

    idf(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))

``tf`` is the field-weighted term frequency and ``|D|`` the field-weighted
document length from the inverted index. Defaults (documented and configurable):

    k1 = 1.5   term-frequency saturation
    b  = 0.75  document-length normalisation

Query terms are counted once (no query-term frequency), matching the standard
BM25 formulation.
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Iterable

from app.config import BM25_B, BM25_K1
from app.search_engine.inverted_index import InvertedIndex


class BM25Model:
    """Stateless BM25 scorer over an ``InvertedIndex``."""

    def __init__(
        self,
        index: InvertedIndex,
        *,
        k1: float = BM25_K1,
        b: float = BM25_B,
    ) -> None:
        self.index = index
        self.k1 = k1
        self.b = b
        self.document_count = index.size
        self.avgdl = index.avg_doc_length
        self.idf_: dict[str, float] = {
            term: math.log(1 + (self.document_count - df + 0.5) / (df + 0.5))
            for term, df in index.df.items()
        }

    def idf(self, term: str) -> float:
        if term in self.idf_:
            return self.idf_[term]
        if self.document_count == 0:
            return 0.0
        # df = 0 for unseen terms
        return math.log(1 + (self.document_count + 0.5) / 0.5)

    def _length_norm(self, doc_idx: int) -> float:
        if self.avgdl <= 0:
            return self.k1 * (1 - self.b)
        return self.k1 * (
            1 - self.b + self.b * (self.index.doc_lengths[doc_idx] / self.avgdl)
        )

    def score(self, tokens: Iterable[str]) -> list[tuple[int, float]]:
        """Return ``(doc_index, bm25_score)`` sorted by relevance desc.

        Only documents with a positive score are returned.
        """
        seen: set[str] = set()
        scores: defaultdict[int, float] = defaultdict(float)

        for term in tokens:
            if term in seen:
                continue
            seen.add(term)

            postings = self.index.get_postings(term)
            if not postings:
                continue

            idf = self.idf_[term]
            numerator_factor = self.k1 + 1
            for doc_idx, tf in postings.items():
                denominator = tf + self._length_norm(doc_idx)
                if denominator <= 0:
                    continue
                scores[doc_idx] += idf * (tf * numerator_factor) / denominator

        results = [(doc_idx, value) for doc_idx, value in scores.items() if value > 0]
        results.sort(key=lambda item: (-item[1], item[0]))
        return results


def build_bm25_model(
    index: InvertedIndex,
    *,
    k1: float = BM25_K1,
    b: float = BM25_B,
) -> BM25Model:
    return BM25Model(index, k1=k1, b=b)
