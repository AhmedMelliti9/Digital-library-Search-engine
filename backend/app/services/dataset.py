from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.config import BOOKS_PATH
from app.models.book import Book

_YEAR_RE = re.compile(r"\b(1[0-9]{3}|20[0-9]{2})\b")


def _get(raw: dict[str, Any], *keys: str, default: Any = None) -> Any:
    """Return the first present, non-empty value among ``keys``.

    Accepts both camelCase and snake_case keys so the loader is tolerant of
    how the dataset was produced.
    """
    for key in keys:
        if key in raw:
            value = raw[key]
            if value not in (None, "", [], {}):
                return value
    return default


def _clean_str(value: Any) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        value = str(value)
    value = re.sub(r"\s+", " ", value).strip()
    return value or None


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _clean_list(value: Any) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for item in _as_list(value):
        text = _clean_str(item)
        if not text:
            continue
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(text)
    return result


def _coerce_year(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if 1000 <= value <= 2100 else None
    if isinstance(value, str):
        match = _YEAR_RE.search(value)
        if match:
            year = int(match.group(1))
            return year if 1000 <= year <= 2100 else None
    return None


def _stable_id(title: str, authors: list[str], isbn: str | None) -> str:
    if isbn:
        digits = re.sub(r"[^0-9Xx]", "", isbn)
        if digits:
            return f"isbn-{digits}"
    digest = hashlib.sha1(f"{title}|{'|'.join(authors)}".encode("utf-8")).hexdigest()[:10]
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40]
    return f"{slug}-{digest}" if slug else f"book-{digest}"


def normalize_book(raw: dict[str, Any]) -> Book | None:
    """Convert a raw record into a ``Book``; return ``None`` if unusable."""
    if not isinstance(raw, dict):
        return None

    title = _clean_str(_get(raw, "title"))
    if not title:
        return None

    authors = _clean_list(_get(raw, "authors", "author_name", "author"))
    categories = _clean_list(_get(raw, "categories", "category"))
    subjects = _clean_list(_get(raw, "subjects", "subject"))

    isbn = _clean_str(_get(raw, "isbn"))
    if isbn:
        isbn = re.sub(r"[^0-9Xx]", "", isbn) or None

    book_id = _clean_str(_get(raw, "id"))
    if not book_id:
        book_id = _stable_id(title, authors, isbn)

    return Book(
        id=book_id,
        title=title,
        authors=authors,
        publication_year=_coerce_year(
            _get(raw, "publicationYear", "publication_year", "year", "first_publish_year")
        ),
        description=_clean_str(_get(raw, "description", "summary")),
        categories=categories,
        subjects=subjects,
        isbn=isbn,
        publisher=_clean_str(_get(raw, "publisher")),
        language=_clean_str(_get(raw, "language")),
        cover_url=_clean_str(_get(raw, "coverUrl", "cover_url")),
        external_url=_clean_str(_get(raw, "externalUrl", "external_url")),
    )


@dataclass
class Dataset:
    books: list[Book] = field(default_factory=list)
    by_id: dict[str, Book] = field(default_factory=dict)
    categories: Counter = field(default_factory=Counter)
    languages: list[str] = field(default_factory=list)
    publishers: list[str] = field(default_factory=list)
    year_min: int | None = None
    year_max: int | None = None

    def __post_init__(self) -> None:
        self.reindex()

    def reindex(self) -> None:
        self.by_id = {book.id: book for book in self.books}
        self.categories = Counter()
        languages: set[str] = set()
        publishers: set[str] = set()
        years: list[int] = []
        for book in self.books:
            for category in book.categories:
                self.categories[category] += 1
            if book.language:
                languages.add(book.language)
            if book.publisher:
                publishers.add(book.publisher)
            if book.publication_year is not None:
                years.append(book.publication_year)
        self.languages = sorted(languages)
        self.publishers = sorted(publishers)
        self.year_min = min(years) if years else None
        self.year_max = max(years) if years else None

    def __len__(self) -> int:
        return len(self.books)

    def get(self, book_id: str) -> Book | None:
        return self.by_id.get(book_id)

    def get_page(self, page: int, limit: int) -> tuple[list[Book], int]:
        page = max(1, page)
        limit = max(1, limit)
        start = (page - 1) * limit
        return self.books[start : start + limit], len(self.books)

    def category_list(self) -> list[dict[str, Any]]:
        return [
            {"category": name, "count": count}
            for name, count in self.categories.most_common()
        ]


def load_dataset(path: str | Path = BOOKS_PATH) -> Dataset:
    """Load and normalize the dataset from a JSON file.

    Supports both a top-level list of books and an object with a ``books`` key.
    Invalid or incomplete records are skipped rather than failing the load.
    """
    dataset_path = Path(path)
    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Book dataset not found at {dataset_path}. "
            "Run scripts/fetch_books.py to generate it."
        )

    data = json.loads(dataset_path.read_text(encoding="utf-8-sig"))

    if isinstance(data, dict):
        raw_books = data.get("books", data.get("data", []))
    elif isinstance(data, list):
        raw_books = data
    else:
        raise ValueError("books.json must contain a list or an object with a 'books' key")

    books: list[Book] = []
    seen: set[str] = set()
    for raw in raw_books:
        book = normalize_book(raw)
        if book is None or book.id in seen:
            continue
        seen.add(book.id)
        books.append(book)

    return Dataset(books)
