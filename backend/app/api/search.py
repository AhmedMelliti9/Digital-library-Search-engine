from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_engine
from app.config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from app.schemas.search import SearchResponse, SearchResultItem
from app.search_engine.ranking import SearchEngine

router = APIRouter(prefix="/api", tags=["search"])

Algorithm = Literal["tfidf", "bm25"]
SortOption = Literal["relevance", "newest", "oldest", "alphabetical"]


@router.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=1, description="Search query"),
    algorithm: Algorithm = Query("bm25"),
    page: int = Query(1, ge=1),
    limit: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    author: str | None = Query(None),
    category: str | None = Query(None),
    language: str | None = Query(None),
    year_from: int | None = Query(None, ge=1000, le=2100),
    year_to: int | None = Query(None, ge=1000, le=2100),
    sort: SortOption = Query("relevance"),
    engine: SearchEngine = Depends(get_engine),
) -> SearchResponse:
    if not q.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Search query must not be empty.",
        )
    if year_from is not None and year_to is not None and year_from > year_to:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="year_from must not be greater than year_to.",
        )

    results = engine.search(
        q,
        algorithm=algorithm,
        page=page,
        limit=limit,
        author=author,
        category=category,
        language=language,
        year_from=year_from,
        year_to=year_to,
        sort=sort,
    )

    items = [
        SearchResultItem(
            **hit.book.to_public(),
            relevance_score=round(hit.score, 6),
        )
        for hit in results.hits
    ]

    return SearchResponse(
        query=results.query,
        algorithm=results.algorithm,
        sort=results.sort,
        total_results=results.total_results,
        page=results.page,
        limit=results.limit,
        results=items,
    )
