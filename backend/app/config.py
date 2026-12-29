from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
BOOKS_PATH = DATA_DIR / "books.json"
STOPWORDS_PATH = DATA_DIR / "stopwords.txt"

APP_NAME = "Digital Library Search Engine"
APP_VERSION = "0.1.0"

CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

BM25_K1 = 1.5
BM25_B = 0.75
