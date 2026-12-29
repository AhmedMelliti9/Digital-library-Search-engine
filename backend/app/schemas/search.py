from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.book import BookOut


class SearchResultItem(BookOut):
    relevance_score: float = Field(alias="relevanceScore")


class SearchResponse(BaseModel):
    query: str
    algorithm: str
    sort: str
    total_results: int
    page: int
    limit: int
    results: list[SearchResultItem]


class BookListResponse(BaseModel):
    total: int
    page: int
    limit: int
    results: list[BookOut]


class CategoryItem(BaseModel):
    category: str
    count: int


class FilterOptions(BaseModel):
    categories: list[CategoryItem]
    languages: list[str]
    publishers: list[str]
    year_min: int | None
    year_max: int | None
