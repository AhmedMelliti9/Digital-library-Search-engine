from __future__ import annotations

import math

import pytest

from app.config import BOOKS_PATH
from app.models.book import Book
from app.search_engine.inverted_index import InvertedIndex
from app.search_engine.preprocessing import preprocess
from app.search_engine.tfidf import TfidfModel, build_tfidf_model
from app.services.dataset import load_dataset


def make_book(book_id: str, **kwargs) -> Book:
    kwargs.setdefault("title", "")
    return Book(id=book_id, **kwargs)


def build(titles: list[str]) -> tuple[InvertedIndex, TfidfModel]:
    books = [make_book(str(i), title=t) for i, t in enumerate(titles)]
    index = InvertedIndex(books)
    return index, TfidfModel(index)


def test_idf_uses_smoothed_formula():
    index, model = build(["alpha beta gamma", "alpha beta", "alpha"])
    n = index.size
    assert model.idf("alpha") == pytest.approx(math.log((n + 1) / (3 + 1)) + 1)
    assert model.idf("beta") == pytest.approx(math.log((n + 1) / (2 + 1)) + 1)
    assert model.idf("gamma") == pytest.approx(math.log((n + 1) / (1 + 1)) + 1)


def test_rarer_terms_have_higher_idf():
    _, model = build(["alpha beta gamma", "alpha beta", "alpha"])
    assert model.idf("gamma") > model.idf("beta") > model.idf("alpha")


def test_single_term_document_cosine_is_one():
    _, model = build(["gamma", "alpha beta"])
    results = model.score(preprocess("gamma"))
    assert results
    doc_idx, score = results[0]
    assert doc_idx == 0
    assert score == pytest.approx(1.0)


def test_all_scores_are_bounded_and_sorted():
    _, model = build(
        [
            "machine learning",
            "machine intelligence",
            "deep learning networks",
        ]
    )
    results = model.score(preprocess("machine learning"))
    assert results
    scores = [score for _, score in results]
    assert scores == sorted(scores, reverse=True)
    assert all(0.0 < score <= 1.0 + 1e-9 for score in scores)


def test_title_match_ranks_above_description_match():
    books = [
        make_book("title", title="machine learning"),
        make_book(
            "desc",
            title="data science",
            description="an introduction to machine learning",
        ),
    ]
    index = InvertedIndex(books)
    model = TfidfModel(index)
    results = dict(model.score(preprocess("machine learning")))
    assert results[0] > results[1]


def test_unknown_terms_return_no_results():
    _, model = build(["alpha beta"])
    assert model.score(preprocess("zzzz")) == []


def test_empty_query_returns_no_results():
    _, model = build(["alpha beta"])
    assert model.score([]) == []


def test_query_vector_skips_unseen_terms():
    _, model = build(["alpha beta", "alpha"])
    qvec = model.query_vector(preprocess("alpha zzzz"))
    assert "alpha" in qvec
    assert "zzzz" not in qvec


def test_document_vectors_and_norms_are_populated():
    index, model = build(["alpha beta", "gamma"])
    assert len(model.doc_tfidf) == index.size
    assert len(model.doc_norms) == index.size
    assert model.document_vector(0)
    assert all(norm > 0 for norm in model.doc_norms)


def test_unseen_idf_is_maximal():
    _, model = build(["alpha beta"])
    assert model.idf("notpresent") > model.idf("alpha")


def test_build_tfidf_model_helper():
    index = InvertedIndex([make_book("a", title="alpha")])
    model = build_tfidf_model(index)
    assert isinstance(model, TfidfModel)
    assert model.score(preprocess("alpha"))


def test_real_dataset_search_returns_ranked_results():
    dataset = load_dataset(BOOKS_PATH)
    model = TfidfModel(InvertedIndex(dataset.books))

    results = model.score(preprocess("artificial intelligence"))
    assert len(results) > 0
    scores = [score for _, score in results]
    assert scores == sorted(scores, reverse=True)
    assert all(0.0 < score <= 1.0 + 1e-9 for score in scores)

    top_book = dataset.books[results[0][0]]
    assert any("Artificial Intelligence" in c for c in top_book.categories)
