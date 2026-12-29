from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from app.models.book import Book


class BookOut(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    title: str
    authors: list[str]
    publication_year: int | None = Field(default=None, alias="publicationYear")
    description: str | None = None
    categories: list[str]
    isbn: str | None = None
    publisher: str | None = None
    language: str | None = None
    cover_url: str | None = Field(default=None, alias="coverUrl")
    external_url: str | None = Field(default=None, alias="externalUrl")

    @classmethod
    def from_book(cls, book: Book) -> "BookOut":
        return cls(**book.to_public())
