from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from app.api.deps import get_dataset
from app.config import APP_NAME, APP_VERSION
from app.schemas.search import CategoryItem, FilterOptions
from app.services.dataset import Dataset

router = APIRouter(prefix="/api", tags=["meta"])


@router.get("/categories", response_model=list[CategoryItem])
def categories(dataset: Dataset = Depends(get_dataset)) -> list[CategoryItem]:
    return [CategoryItem(**item) for item in dataset.category_list()]


@router.get("/filters", response_model=FilterOptions)
def filters(dataset: Dataset = Depends(get_dataset)) -> FilterOptions:
    return FilterOptions(
        categories=[CategoryItem(**item) for item in dataset.category_list()],
        languages=dataset.languages,
        publishers=dataset.publishers,
        year_min=dataset.year_min,
        year_max=dataset.year_max,
    )


@router.get("/health")
def health(request: Request) -> dict:
    dataset = getattr(request.app.state, "dataset", None)
    engine = getattr(request.app.state, "engine", None)
    return {
        "status": "ok",
        "app": APP_NAME,
        "version": APP_VERSION,
        "documents": len(dataset) if dataset is not None else 0,
        "index_ready": engine is not None,
        "algorithms": ["tfidf", "bm25"],
    }
