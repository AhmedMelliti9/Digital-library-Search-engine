from __future__ import annotations

import math

import pytest

from app.config import BOOKS_PATH, BM25_B, BM25_K1
from app.models.book import Book
from app.search_engine.bm25 import BM25Model, build_bm25_model
from app.search_engine.inverted_index import InvertedIndex
from app.search_engine.preprocessing import preprocess
from app.services.dataset import load_dataset


def make_book(book_id: str, **kwargs) -> Book:
    kwargs.setdefault("title", "")
    return Book(id=book_id, **kwargs)


def build(titles: list[str], **kwargs) -> tuple[InvertedIndex, BM25Model]:
    books = [make_book(str(i), title=t) for i, t in enumerate(titles)]
    index = InvertedIndex(books)
    return index, BM25Model(index, **kwargs)


def test_default_parameters():
    _, model = build(["alpha"])
    assert model.k1 == BM25_K1 == 1.5
    assert model.b == BM25_B == 0.75


def test_idf_uses_positive_lucene_formula():
    index, model = build(["alpha beta gamma", "alpha beta", "alpha"])
    n = index.size
    assert model.idf("alpha") == pytest.approx(math.log(1 + (n - 3 + 0.5) / (3 + 0.5)))
    assert model.idf("beta") == pytest.approx(math.log(1 + (n - 2 + 0.5) / (2 + 0.5)))
    assert model.idf("gamma") == pytest.approx(math.log(1 + (n - 1 + 0.5) / (1 + 0.5)))
    assert model.idf("alpha") > 0


def test_rarer_terms_have_higher_idf():
    _, model = build(["alpha beta gamma", "alpha beta", "alpha"])
    assert model.idf("gamma") > model.idf("beta") > model.idf("alpha")


def test_unseen_term_idf_is_largest_positive():
    _, model = build(["alpha beta"])
    assert model.idf("missing") > model.idf("alpha") > 0


def test_k1_zero_makes_term_frequency_binary():
    _, model = build(["alpha", "alpha beta"], k1=0.0)
    results = dict(model.score(preprocess("alpha")))
    expected = model.idf("alpha")
    assert results[0] == pytest.approx(expected)
    assert results[1] == pytest.approx(expected)


def test_length_normalisation_penalises_longer_documents():
    books = [
        make_book("short", title="retrieval"),
        make_book("long", title="retrieval alpha beta gamma delta"),
    ]
    model = BM25Model(InvertedIndex(books))
    results = dict(model.score(preprocess("retrieval")))
    assert results[0] > results[1]


def test_higher_term_frequency_scores_higher_without_length_bias():
    _, model = build(["alpha", "alpha alpha"], b=0.0)
    results = dict(model.score(preprocess("alpha")))
    assert results[1] > results[0]


def test_repeated_query_terms_are_counted_once():
    _, model = build(["alpha beta", "alpha"])
    once = dict(model.score(preprocess("alpha")))
    twice = dict(model.score(preprocess("alpha alpha")))
    assert once == pytest.approx(twice)


def test_empty_and_unknown_queries_return_nothing():
    _, model = build(["alpha beta"])
    assert model.score([]) == []
    assert model.score(preprocess("zzzz")) == []


def test_scores_sorted_and_positive():
    _, model = build(
        ["machine learning", "machine intelligence", "deep learning"]
    )
    results = model.score(preprocess("machine learning"))
    scores = [s for _, s in results]
    assert scores == sorted(scores, reverse=True)
    assert all(s > 0 for s in scores)


def test_build_bm25_model_helper():
    index = InvertedIndex([make_book("a", title="alpha")])
    model = build_bm25_model(index)
    assert isinstance(model, BM25Model)
    assert model.score(preprocess("alpha"))


def test_real_dataset_ranks_ai_books_first():
    dataset = load_dataset(BOOKS_PATH)
    model = BM25Model(InvertedIndex(dataset.books))
    results = model.score(preprocess("artificial intelligence"))
    assert results
    scores = [s for _, s in results]
    assert scores == sorted(scores, reverse=True)
    top_book = dataset.books[results[0][0]]
    assert any("Artificial Intelligence" in c for c in top_book.categories)
