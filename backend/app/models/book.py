from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Book:
    id: str
    title: str
    authors: list[str] = field(default_factory=list)
    publication_year: int | None = None
    description: str | None = None
    categories: list[str] = field(default_factory=list)
    subjects: list[str] = field(default_factory=list)
    isbn: str | None = None
    publisher: str | None = None
    language: str | None = None
    cover_url: str | None = None
    external_url: str | None = None

    def to_public(self) -> dict[str, Any]:
        """Serialize using the camelCase contract exposed by the API."""
        return {
            "id": self.id,
            "title": self.title,
            "authors": list(self.authors),
            "publicationYear": self.publication_year,
            "description": self.description,
            "categories": list(self.categories),
            "isbn": self.isbn,
            "publisher": self.publisher,
            "language": self.language,
            "coverUrl": self.cover_url,
            "externalUrl": self.external_url,
        }

    def searchable_fields(self) -> dict[str, str]:
        """Field -> text mapping consumed by the IR indexer."""
        return {
            "title": self.title,
            "authors": " ".join(self.authors),
            "categories": " ".join(self.categories),
            "subjects": " ".join(self.subjects),
            "description": self.description or "",
            "publisher": self.publisher or "",
        }
