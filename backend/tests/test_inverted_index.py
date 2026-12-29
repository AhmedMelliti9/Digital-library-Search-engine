from __future__ import annotations

import pytest

from app.config import BOOKS_PATH
from app.models.book import Book
from app.search_engine.inverted_index import (
    DEFAULT_FIELD_WEIGHTS,
    InvertedIndex,
    build_inverted_index,
)
from app.services.dataset import load_dataset


def make_book(book_id: str, **kwargs) -> Book:
    kwargs.setdefault("title", "")
    return Book(id=book_id, **kwargs)


def test_index_maps_terms_to_documents():
    books = [
        make_book("a", title="Artificial Intelligence"),
        make_book("b", title="Machine Learning"),
        make_book("c", title="Artificial Intelligence and Machine Learning"),
    ]
    index = InvertedIndex(books)

    assert index.size == 3
    assert set(index.get_postings("artificial")) == {0, 2}
    assert set(index.get_postings("machine")) == {1, 2}
    assert index.document_frequency("intelligence") == 2
    assert index.get_postings("missing") == {}


def test_title_terms_are_boosted_above_description_terms():
    books = [
        make_book("title-doc", title="retrieval"),
        make_book("desc-doc", title="other", description="retrieval"),
    ]
    index = InvertedIndex(books)
    postings = index.get_postings("retrieval")

    assert postings[0] == DEFAULT_FIELD_WEIGHTS["title"]
    assert postings[1] == DEFAULT_FIELD_WEIGHTS["description"]
    assert postings[0] > postings[1]


def test_author_and_category_boosts_apply():
    books = [
        make_book("a", title="book", authors=["Orwell"]),
        make_book("b", title="book", categories=["Fiction"]),
        make_book("c", title="book", description="orwell fiction"),
    ]
    index = InvertedIndex(books)
    assert index.get_postings("orwell")[0] == DEFAULT_FIELD_WEIGHTS["authors"]
    assert index.get_postings("fiction")[1] == DEFAULT_FIELD_WEIGHTS["categories"]
    assert index.get_postings("orwell")[2] == DEFAULT_FIELD_WEIGHTS["description"]


def test_term_frequency_accumulates_across_fields():
    books = [
        make_book(
            "a",
            title="neural",
            description="neural about neural",
        )
    ]
    index = InvertedIndex(books)
    # title 1 x 3 + description 2 x 1
    assert index.get_postings("neural")[0] == 3.0 + 2.0


def test_stopwords_are_not_indexed():
    index = InvertedIndex([make_book("a", title="The Machine and the Method")])
    assert "the" not in index.index
    assert "and" not in index.index
    assert "machine" in index.index


def test_technical_terms_are_indexed():
    index = InvertedIndex([make_book("a", title="C++ Programming with C#")])
    assert "c++" in index.index
    assert "c#" in index.index


def test_document_lengths_and_average():
    books = [
        make_book("a", title="alpha beta"),  # 2 title tokens x 3 = 6
        make_book("b", title="gamma"),  # 1 x 3 = 3
    ]
    index = InvertedIndex(books)
    assert index.doc_lengths == [6.0, 3.0]
    assert index.avg_doc_length == pytest.approx(4.5)


def test_missing_fields_do_not_break_the_index():
    books = [make_book("empty"), make_book("ok", title="Python")]
    index = InvertedIndex(books)
    assert index.size == 2
    assert index.doc_lengths[0] == 0.0
    assert index.get_postings("python")[1] == DEFAULT_FIELD_WEIGHTS["title"]


def test_empty_collection():
    index = build_inverted_index([])
    assert index.size == 0
    assert index.vocabulary_size == 0
    assert index.avg_doc_length == 0.0
    assert index.stats()["documents"] == 0


def test_custom_field_weights_override_defaults():
    books = [
        make_book("a", title="topic"),
        make_book("b", description="topic"),
    ]
    index = InvertedIndex(books, field_weights={"title": 10.0, "description": 1.0})
    postings = index.get_postings("topic")
    assert postings[0] == 10.0
    assert postings[1] == 1.0


def test_real_dataset_indexes_cleanly():
    dataset = load_dataset(BOOKS_PATH)
    index = InvertedIndex(dataset.books)

    assert index.size == len(dataset)
    assert index.vocabulary_size > 500
    assert index.avg_doc_length > 0
    assert "the" not in index.index
    assert all(0 <= doc_idx < index.size for p in index.index.values() for doc_idx in p)
