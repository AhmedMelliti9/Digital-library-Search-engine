from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_dataset
from app.config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from app.schemas.book import BookOut
from app.schemas.search import BookListResponse
from app.services.dataset import Dataset

router = APIRouter(prefix="/api/books", tags=["books"])


@router.get("", response_model=BookListResponse)
def list_books(
    page: int = Query(1, ge=1),
    limit: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    dataset: Dataset = Depends(get_dataset),
) -> BookListResponse:
    books, total = dataset.get_page(page, limit)
    return BookListResponse(
        total=total,
        page=page,
        limit=limit,
        results=[BookOut.from_book(book) for book in books],
    )


@router.get("/{book_id}", response_model=BookOut)
def get_book(book_id: str, dataset: Dataset = Depends(get_dataset)) -> BookOut:
    book = dataset.get(book_id)
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book '{book_id}' was not found.",
        )
    return BookOut.from_book(book)
