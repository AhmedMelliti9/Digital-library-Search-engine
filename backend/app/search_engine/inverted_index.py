"""Inverted index construction for the digital library search engine.

Each book is represented as a bag of weighted terms. Field boosts let a term
that appears in a title or an author count more than the same term buried in a
long description:

    title × 3, authors × 2, categories × 2, subjects × 1, description × 1

The index maps ``term -> {doc_index: weighted_tf}`` and also records per-document
lengths (used by BM25 length normalisation) and document frequencies (used by
TF-IDF and BM25). The index is intended to be built once at application startup.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Iterable

from app.models.book import Book
from app.search_engine.preprocessing import Preprocessor

DEFAULT_FIELD_WEIGHTS: dict[str, float] = {
    "title": 3.0,
    "authors": 2.0,
    "categories": 2.0,
    "subjects": 1.0,
    "description": 1.0,
    "publisher": 0.5,
}


class InvertedIndex:
    """Field-weighted inverted index over a collection of books."""

    def __init__(
        self,
        books: Iterable[Book],
        *,
        preprocessor: Preprocessor | None = None,
        field_weights: dict[str, float] | None = None,
    ) -> None:
        self.books: list[Book] = list(books)
        self.preprocessor = preprocessor or Preprocessor()
        self.field_weights: dict[str, float] = {
            **DEFAULT_FIELD_WEIGHTS,
            **(field_weights or {}),
        }
        self.doc_ids: list[str] = []
        self.index: dict[str, dict[int, float]] = {}
        self.doc_lengths: list[float] = []
        self.df: dict[str, int] = {}
        self.avg_doc_length: float = 0.0
        self._build()

    def _build(self) -> None:
        index: defaultdict[str, dict[int, float]] = defaultdict(dict)
        doc_ids: list[str] = []
        doc_lengths: list[float] = []
        df: Counter[str] = Counter()

        for doc_idx, book in enumerate(self.books):
            doc_ids.append(book.id)
            term_frequencies: defaultdict[str, float] = defaultdict(float)

            for field_name, text in book.searchable_fields().items():
                weight = self.field_weights.get(field_name, 1.0)
                if weight <= 0 or not text:
                    continue
                for token in self.preprocessor.preprocess(text):
                    term_frequencies[token] += weight

            doc_lengths.append(float(sum(term_frequencies.values())))

            for term, weighted_tf in term_frequencies.items():
                index[term][doc_idx] = weighted_tf
                df[term] += 1

        self.doc_ids = doc_ids
        self.index = dict(index)
        self.doc_lengths = doc_lengths
        self.df = dict(df)
        self.avg_doc_length = (
            sum(doc_lengths) / len(doc_lengths) if doc_lengths else 0.0
        )

    @property
    def size(self) -> int:
        """Number of documents in the collection."""
        return len(self.doc_ids)

    @property
    def vocabulary_size(self) -> int:
        """Number of distinct terms in the index."""
        return len(self.index)

    def get_postings(self, term: str) -> dict[int, float]:
        """Return ``{doc_index: weighted_tf}`` for a term (empty if absent)."""
        return self.index.get(term, {})

    def document_frequency(self, term: str) -> int:
        return self.df.get(term, 0)

    def terms(self) -> Iterable[str]:
        return self.index.keys()

    def stats(self) -> dict[str, float | int]:
        return {
            "documents": self.size,
            "vocabulary": self.vocabulary_size,
            "average_document_length": round(self.avg_doc_length, 3),
        }


def build_inverted_index(
    books: Iterable[Book],
    *,
    preprocessor: Preprocessor | None = None,
    field_weights: dict[str, float] | None = None,
) -> InvertedIndex:
    """Convenience builder mirroring the class constructor."""
    return InvertedIndex(books, preprocessor=preprocessor, field_weights=field_weights)
