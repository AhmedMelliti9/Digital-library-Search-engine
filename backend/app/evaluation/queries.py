"""Query set with deterministic relevance judgments for offline evaluation.

Relevance is derived from the corpus itself so the judgments stay reproducible
as the dataset evolves. Each query has an explicit rule (author, category, or
title) that defines the set of documents a human would consider relevant. This
is a pragmatic substitute for hand-labeled qrels in a small academic project.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from app.models.book import Book

Predicate = Callable[[Book], bool]


@dataclass(frozen=True)
class QueryCase:
    query: str
    label: str
    predicate: Predicate


def author_contains(name: str) -> Predicate:
    needle = name.lower()

    def predicate(book: Book) -> bool:
        return any(needle in author.lower() for author in book.authors)

    return predicate


def category_is(category: str) -> Predicate:
    wanted = category.lower()

    def predicate(book: Book) -> bool:
        return any(wanted == item.lower() for item in book.categories)

    return predicate


def title_contains(phrase: str) -> Predicate:
    needle = phrase.lower()

    def predicate(book: Book) -> bool:
        return needle in book.title.lower()

    return predicate


def category_or_title(category: str, phrase: str) -> Predicate:
    by_category = category_is(category)
    by_title = title_contains(phrase)

    def predicate(book: Book) -> bool:
        return by_category(book) or by_title(book)

    return predicate


QUERIES: list[QueryCase] = [
    QueryCase("asimov", "Author: Isaac Asimov", author_contains("Asimov")),
    QueryCase(
        "nietzsche", "Author: Friedrich Nietzsche", author_contains("Nietzsche")
    ),
    QueryCase(
        "sanderson", "Author: Brandon Sanderson", author_contains("Sanderson")
    ),
    QueryCase(
        "martha wells", "Author: Martha Wells", author_contains("Martha Wells")
    ),
    QueryCase(
        "robert jordan", "Author: Robert Jordan", author_contains("Robert Jordan")
    ),
    QueryCase(
        "artificial intelligence",
        "Category: Artificial Intelligence",
        category_or_title("Artificial Intelligence", "artificial intelligence"),
    ),
    QueryCase(
        "machine learning",
        "Category: Machine Learning",
        category_or_title("Machine Learning", "machine learning"),
    ),
    QueryCase(
        "data science",
        "Category: Data Science",
        category_or_title("Data Science", "data science"),
    ),
    QueryCase(
        "political science",
        "Category: Political Science",
        category_or_title("Political Science", "political science"),
    ),
    QueryCase(
        "operating systems",
        "Category: Operating Systems",
        category_or_title("Operating Systems", "operating systems"),
    ),
    QueryCase(
        "surface detail",
        "Title: Surface Detail",
        title_contains("surface detail"),
    ),
    QueryCase(
        "rogue protocol",
        "Title: Rogue Protocol",
        title_contains("rogue protocol"),
    ),
    QueryCase(
        "demon seed", "Title: Demon Seed", title_contains("demon seed")
    ),
    QueryCase(
        "a thousand brains",
        "Title: A Thousand Brains",
        title_contains("a thousand brains"),
    ),
]
