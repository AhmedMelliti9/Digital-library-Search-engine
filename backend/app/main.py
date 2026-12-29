from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import books, meta, search
from app.config import APP_NAME, APP_VERSION, CORS_ORIGINS
from app.search_engine.ranking import SearchEngine
from app.services.dataset import load_dataset


@asynccontextmanager
async def lifespan(app: FastAPI):
    dataset = load_dataset()
    engine = SearchEngine(dataset.books)
    app.state.dataset = dataset
    app.state.engine = engine
    try:
        yield
    finally:
        app.state.dataset = None
        app.state.engine = None


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "Search and information retrieval system for a digital library, "
        "powered by TF-IDF and BM25."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(books.router)
app.include_router(search.router)
app.include_router(meta.router)
