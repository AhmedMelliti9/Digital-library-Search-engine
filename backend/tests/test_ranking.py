from __future__ import annotations

import pytest

from app.config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from app.models.book import Book
from app.search_engine.ranking import SearchEngine


def sample_books() -> list[Book]:
    return [
        Book(
            id="z",
            title="Zeta machine learning",
            authors=["Alice Smith"],
            categories=["Machine Learning"],
            language="English",
            publication_year=2020,
        ),
        Book(
            id="a",
            title="Alpha machine learning",
            authors=["Bob Jones"],
            categories=["Machine Learning"],
            language="English",
            publication_year=2015,
        ),
        Book(
            id="b",
            title="Beta machine learning",
            authors=["Alice Smith"],
            categories=["Machine Learning"],
            language="French",
            publication_year=1990,
        ),
        Book(
            id="d",
            title="Database systems",
            authors=["Carol Danvers"],
            categories=["Databases"],
            language="English",
            publication_year=2010,
        ),
    ]


@pytest.fixture()
def engine() -> SearchEngine:
    return SearchEngine(sample_books())


def ids(results) -> list[str]:
    return [hit.book.id for hit in results.hits]


def test_relevance_search_returns_only_matching_books(engine):
    results = engine.search("machine learning")
    assert results.total_results == 3
    assert set(ids(results)) == {"z", "a", "b"}
    scores = [hit.score for hit in results.hits]
    assert scores == sorted(scores, reverse=True)


def test_algorithm_selection(engine):
    tfidf = engine.search("machine learning", algorithm="tfidf")
    bm25 = engine.search("machine learning", algorithm="BM25")
    assert tfidf.algorithm == "tfidf"
    assert bm25.algorithm == "bm25"
    assert tfidf.total_results == bm25.total_results == 3


def test_invalid_algorithm_raises(engine):
    with pytest.raises(ValueError):
        engine.search("machine learning", algorithm="lsi")


def test_invalid_sort_raises(engine):
    with pytest.raises(ValueError):
        engine.search("machine learning", sort="random")


def test_empty_query_returns_no_results(engine):
    assert engine.search("   ").total_results == 0


def test_author_filter_refines_results(engine):
    results = engine.search("machine learning", author="alice")
    assert set(ids(results)) == {"z", "b"}
    assert results.filters["author"] == "alice"


def test_category_filter_can_remove_all_matches(engine):
    results = engine.search("machine learning", category="Databases")
    assert results.total_results == 0


def test_language_filter(engine):
    results = engine.search("machine learning", language="French")
    assert ids(results) == ["b"]


def test_year_range_filters(engine):
    assert ids(engine.search("machine learning", year_from=2016)) == ["z"]
    assert ids(engine.search("machine learning", year_to=1995)) == ["b"]


def test_year_filter_excludes_missing_years():
    books = sample_books() + [
        Book(
            id="n",
            title="Unknown machine learning",
            categories=["Machine Learning"],
            language="English",
            publication_year=None,
        )
    ]
    results = SearchEngine(books).search("machine learning", year_from=1900)
    assert "n" not in ids(results)


def test_sort_newest(engine):
    results = engine.search("machine learning", sort="newest")
    assert ids(results) == ["z", "a", "b"]


def test_sort_oldest(engine):
    results = engine.search("machine learning", sort="oldest")
    assert ids(results) == ["b", "a", "z"]


def test_sort_alphabetical(engine):
    results = engine.search("machine learning", sort="alphabetical")
    assert ids(results) == ["a", "b", "z"]


def test_pagination(engine):
    page1 = engine.search("machine learning", page=1, limit=2)
    assert len(page1.hits) == 2
    assert page1.total_results == 3

    page2 = engine.search("machine learning", page=2, limit=2)
    assert len(page2.hits) == 1
    assert page2.total_results == 3

    assert set(ids(page1)) | set(ids(page2)) == {"z", "a", "b"}


def test_pagination_bounds_are_clamped(engine):
    results = engine.search("machine learning", page=0, limit=10_000)
    assert results.page == 1
    assert results.limit == MAX_PAGE_SIZE
    assert results.limit >= DEFAULT_PAGE_SIZE or results.total_results < MAX_PAGE_SIZE


def test_filters_refine_but_do_not_replace_scoring(engine):
    # "database" is only in doc d, so a machine-learning query + database
    # category must yield nothing rather than falling back to filtered browsing.
    results = engine.search("database", category="Machine Learning")
    assert results.total_results == 0
    assert ids(engine.search("database")) == ["d"]


def test_results_metadata_is_populated(engine):
    results = engine.search("machine learning", algorithm="tfidf", sort="newest")
    assert results.query == "machine learning"
    assert results.algorithm == "tfidf"
    assert results.sort == "newest"
    assert results.page == 1
    assert results.limit == DEFAULT_PAGE_SIZE
