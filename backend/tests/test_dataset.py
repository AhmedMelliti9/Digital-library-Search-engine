from __future__ import annotations

import json

import pytest

from app.config import BOOKS_PATH
from app.services.dataset import Dataset, load_dataset, normalize_book


def test_normalize_minimal_book_generates_id():
    book = normalize_book({"title": "  A   Test Book  "})
    assert book is not None
    assert book.title == "A Test Book"
    assert book.id
    assert book.authors == []
    assert book.categories == []
    assert book.publication_year is None
    assert book.cover_url is None


def test_normalize_requires_title():
    assert normalize_book({"author": "Nobody"}) is None
    assert normalize_book({"title": "   "}) is None
    assert normalize_book("not a dict") is None  # type: ignore[arg-type]


def test_accepts_camel_and_snake_case():
    camel = normalize_book(
        {"title": "T1", "publicationYear": 2020, "coverUrl": "http://x/c.jpg"}
    )
    snake = normalize_book(
        {"title": "T2", "publication_year": 2021, "cover_url": "http://x/s.jpg"}
    )
    assert camel.publication_year == 2020
    assert camel.cover_url == "http://x/c.jpg"
    assert snake.publication_year == 2021
    assert snake.cover_url == "http://x/s.jpg"


def test_year_coercion():
    assert normalize_book({"title": "T", "year": "Published 1999."}).publication_year == 1999
    assert normalize_book({"title": "T", "year": 1600}).publication_year == 1600
    assert normalize_book({"title": "T", "year": "unknown"}).publication_year is None
    assert normalize_book({"title": "T", "year": 99}).publication_year is None


def test_list_coercion_and_dedupe():
    book = normalize_book(
        {
            "title": "T",
            "authors": "Solo Author",
            "categories": ["AI", "ai", "Science"],
        }
    )
    assert book.authors == ["Solo Author"]
    assert book.categories == ["AI", "Science"]


def test_stable_id_prefers_isbn():
    book = normalize_book({"title": "T", "isbn": "978-0-13-461099-3"})
    assert book.id == "isbn-9780134610993"


def test_generated_id_is_stable():
    raw = {"title": "Same Title", "authors": ["A. Author"]}
    assert normalize_book(raw).id == normalize_book(dict(raw)).id


def test_load_dataset_from_list(tmp_path):
    path = tmp_path / "books.json"
    path.write_text(
        json.dumps([{"title": "One"}, {"title": "Two"}, {"title": ""}]),
        encoding="utf-8",
    )
    dataset = load_dataset(path)
    assert len(dataset) == 2
    assert all(book.title for book in dataset.books)


def test_load_dataset_from_object_and_dedupe(tmp_path):
    payload = {
        "count": 3,
        "books": [
            {"id": "b1", "title": "One"},
            {"id": "b1", "title": "Duplicate id"},
            {"id": "b2", "title": "Two", "publicationYear": 2001},
        ],
    }
    path = tmp_path / "books.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    dataset = load_dataset(path)
    assert len(dataset) == 2
    assert dataset.get("b2").publication_year == 2001


def test_load_dataset_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_dataset(tmp_path / "nope.json")


def test_dataset_metadata_and_pagination():
    dataset = Dataset(
        [
            normalize_book(
                {"id": "a", "title": "A", "categories": ["X"], "language": "English"}
            ),
            normalize_book(
                {
                    "id": "b",
                    "title": "B",
                    "categories": ["X", "Y"],
                    "language": "French",
                    "publicationYear": 2010,
                }
            ),
            normalize_book(
                {"id": "c", "title": "C", "publisher": "Pub", "publicationYear": 1990}
            ),
        ]
    )
    assert dataset.categories["X"] == 2
    assert dataset.year_min == 1990
    assert dataset.year_max == 2010
    assert "French" in dataset.languages
    assert "Pub" in dataset.publishers

    page, total = dataset.get_page(page=1, limit=2)
    assert total == 3 and len(page) == 2
    page2, _ = dataset.get_page(page=2, limit=2)
    assert len(page2) == 1


def test_real_dataset_loads():
    assert BOOKS_PATH.exists(), "books.json should be committed"
    dataset = load_dataset(BOOKS_PATH)
    assert 500 <= len(dataset) <= 1000
    assert all(book.title for book in dataset.books)
    assert len(dataset.categories) > 0
