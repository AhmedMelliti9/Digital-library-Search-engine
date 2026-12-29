from __future__ import annotations

from fastapi import HTTPException, Request, status

from app.services.dataset import Dataset
from app.search_engine.ranking import SearchEngine


def get_dataset(request: Request) -> Dataset:
    dataset = getattr(request.app.state, "dataset", None)
    if dataset is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Dataset is not loaded.",
        )
    return dataset


def get_engine(request: Request) -> SearchEngine:
    engine = getattr(request.app.state, "engine", None)
    if engine is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Search engine is not ready.",
        )
    return engine
