"""Unified search orchestration: scoring, filtering, sorting, and pagination.

``SearchEngine`` owns the inverted index and both ranking models, and exposes a
single ``search`` method used by the API layer. Retrieval is always driven by
the information-retrieval score; filters then refine the ranked candidates and
sorting/pagination apply last.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from app.config import BM25_B, BM25_K1, DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from app.models.book import Book
from app.search_engine.bm25 import BM25Model
from app.search_engine.inverted_index import InvertedIndex
from app.search_engine.preprocessing import Preprocessor
from app.search_engine.tfidf import TfidfModel

_ALGORITHMS = {
    "tfidf": "tfidf",
    "tf-idf": "tfidf",
    "tf_idf": "tfidf",
    "bm25": "bm25",
}

_SORTS = {
    "relevance": "relevance",
    "newest": "newest",
    "oldest": "oldest",
    "alphabetical": "alphabetical",
    "title": "alphabetical",
    "alpha": "alphabetical",
}


@dataclass
class SearchHit:
    book: Book
    score: float


@dataclass
class SearchResults:
    query: str
    algorithm: str
    sort: str
    total_results: int
    page: int
    limit: int
    hits: list[SearchHit] = field(default_factory=list)
    filters: dict[str, object] = field(default_factory=dict)


class SearchEngine:
    """Owns the index and ranking models and runs the full retrieval flow."""

    def __init__(
        self,
        books: Iterable[Book],
        *,
        preprocessor: Preprocessor | None = None,
        field_weights: dict[str, float] | None = None,
        k1: float = BM25_K1,
        b: float = BM25_B,
    ) -> None:
        self.books: list[Book] = list(books)
        self.preprocessor = preprocessor or Preprocessor()
        self.index = InvertedIndex(
            self.books,
            preprocessor=self.preprocessor,
            field_weights=field_weights,
        )
        self.tfidf = TfidfModel(self.index)
        self.bm25 = BM25Model(self.index, k1=k1, b=b)

    def _resolve_algorithm(self, algorithm: str) -> str:
        key = (algorithm or "").strip().lower()
        if key not in _ALGORITHMS:
            raise ValueError(
                f"Unknown algorithm '{algorithm}'. Use 'tfidf' or 'bm25'."
            )
        return _ALGORITHMS[key]

    def _resolve_sort(self, sort: str) -> str:
        key = (sort or "relevance").strip().lower()
        if key not in _SORTS:
            raise ValueError(
                f"Unknown sort '{sort}'. Use relevance, newest, oldest, or alphabetical."
            )
        return _SORTS[key]

    def _scored(
        self, tokens: list[str], algorithm: str
    ) -> list[tuple[int, float]]:
        if algorithm == "tfidf":
            return self.tfidf.score(tokens)
        return self.bm25.score(tokens)

    @staticmethod
    def _matches_filters(
        book: Book,
        *,
        author: str | None,
        category: str | None,
        language: str | None,
        year_from: int | None,
        year_to: int | None,
    ) -> bool:
        if author:
            needle = author.strip().lower()
            if not any(needle in name.lower() for name in book.authors):
                return False
        if category:
            wanted = category.strip().lower()
            if not any(wanted == cat.lower() for cat in book.categories):
                return False
        if language:
            wanted = language.strip().lower()
            if not book.language or book.language.lower() != wanted:
                return False
        year = book.publication_year
        if year_from is not None and (year is None or year < year_from):
            return False
        if year_to is not None and (year is None or year > year_to):
            return False
        return True

    @staticmethod
    def _sort_hits(hits: list[SearchHit], sort: str) -> list[SearchHit]:
        if sort == "relevance":
            return hits
        if sort == "newest":
            return sorted(
                hits,
                key=lambda h: (
                    h.book.publication_year is None,
                    -(h.book.publication_year or 0),
                    -h.score,
                ),
            )
        if sort == "oldest":
            return sorted(
                hits,
                key=lambda h: (
                    h.book.publication_year is None,
                    h.book.publication_year or 0,
                    -h.score,
                ),
            )
        return sorted(
            hits, key=lambda h: (h.book.title.lower(), -h.score)
        )

    def search(
        self,
        query: str,
        *,
        algorithm: str = "bm25",
        page: int = 1,
        limit: int = DEFAULT_PAGE_SIZE,
        author: str | None = None,
        category: str | None = None,
        language: str | None = None,
        year_from: int | None = None,
        year_to: int | None = None,
        sort: str = "relevance",
    ) -> SearchResults:
        canonical_algorithm = self._resolve_algorithm(algorithm)
        canonical_sort = self._resolve_sort(sort)

        filters: dict[str, object] = {}
        for name, value in (
            ("author", author),
            ("category", category),
            ("language", language),
            ("year_from", year_from),
            ("year_to", year_to),
        ):
            if value is not None and value != "":
                filters[name] = value

        page = max(1, int(page))
        limit = max(1, min(int(limit), MAX_PAGE_SIZE))

        tokens = self.preprocessor.preprocess(query)
        if not tokens:
            return SearchResults(
                query=query,
                algorithm=canonical_algorithm,
                sort=canonical_sort,
                total_results=0,
                page=page,
                limit=limit,
                hits=[],
                filters=filters,
            )

        scored = self._scored(tokens, canonical_algorithm)

        hits: list[SearchHit] = []
        for doc_idx, score in scored:
            book = self.books[doc_idx]
            if not self._matches_filters(
                book,
                author=author,
                category=category,
                language=language,
                year_from=year_from,
                year_to=year_to,
            ):
                continue
            hits.append(SearchHit(book=book, score=score))

        hits = self._sort_hits(hits, canonical_sort)

        total = len(hits)
        start = (page - 1) * limit
        page_hits = hits[start : start + limit]

        return SearchResults(
            query=query,
            algorithm=canonical_algorithm,
            sort=canonical_sort,
            total_results=total,
            page=page,
            limit=limit,
            hits=page_hits,
            filters=filters,
        )
