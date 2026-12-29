"""Build a local book dataset from the Open Library Search API.

Usage (from the backend directory):
    python scripts/fetch_books.py --target 800 --out data/books.json

The script is only used during dataset preparation. Searches at runtime never
touch the network; they read the generated ``books.json`` file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

SEARCH_URL = "https://openlibrary.org/search.json"
FIELDS = (
    "key,title,author_name,first_publish_year,isbn,publisher,"
    "language,subject,cover_i,first_sentence"
)
USER_AGENT = "DigitalLibrarySearchEngine/0.1 (academic project)"

# (query, canonical category) pairs used to gather a broad, balanced collection.
SUBJECT_QUERIES: list[tuple[str, str]] = [
    ('subject:"artificial intelligence"', "Artificial Intelligence"),
    ('subject:"machine learning"', "Machine Learning"),
    ('subject:"computer science"', "Computer Science"),
    ("subject:programming", "Programming"),
    ("subject:algorithms", "Algorithms"),
    ('subject:"data science"', "Data Science"),
    ('subject:"database management"', "Databases"),
    ('subject:"computer networks"', "Computer Networks"),
    ('subject:"operating systems"', "Operating Systems"),
    ('subject:"software engineering"', "Software Engineering"),
    ("subject:mathematics", "Mathematics"),
    ("subject:physics", "Physics"),
    ("subject:biology", "Biology"),
    ("subject:history", "History"),
    ("subject:philosophy", "Philosophy"),
    ("subject:psychology", "Psychology"),
    ("subject:economics", "Economics"),
    ("subject:business", "Business"),
    ('subject:"political science"', "Political Science"),
    ("subject:education", "Education"),
    ("subject:medicine", "Medicine"),
    ("subject:engineering", "Engineering"),
    ("subject:poetry", "Poetry"),
    ('subject:"science fiction"', "Science Fiction"),
    ("subject:fantasy", "Fantasy"),
    ('subject:"self-help"', "Self-Help"),
]

LANGUAGE_MAP = {
    "eng": "English",
    "en": "English",
    "ger": "German",
    "fre": "French",
    "spa": "Spanish",
    "ita": "Italian",
    "rus": "Russian",
    "por": "Portuguese",
    "dut": "Dutch",
    "jpn": "Japanese",
    "chi": "Chinese",
    "ara": "Arabic",
    "hin": "Hindi",
}

NOISE_SUBJECTS = {
    "nonfiction",
    "open_syllabus_project",
    "in library",
    "protected daisy",
    "accessible book",
    "long now manual for civilization",
}


def clean_text(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    value = re.sub(r"\s+", " ", value).strip()
    return value or None


def clean_subject(value: object) -> str | None:
    subject = clean_text(value)
    if not subject:
        return None
    if len(subject) < 2 or len(subject) > 60:
        return None
    if any(ord(ch) > 127 for ch in subject):
        return None
    if subject.lower() in NOISE_SUBJECTS:
        return None
    if re.fullmatch(r"[\d\s.,-]+", subject):
        return None
    return subject


def as_list(value: object) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def first_sentence(doc: dict) -> str | None:
    raw = doc.get("first_sentence")
    if isinstance(raw, list):
        raw = " ".join(str(item) for item in raw if item)
    sentence = clean_text(raw)
    if not sentence:
        return None
    if sum(1 for ch in sentence if ord(ch) > 127) > len(sentence) * 0.2:
        return None
    return sentence


def pick_isbn(values: list) -> str | None:
    candidates = []
    for value in values:
        if not isinstance(value, str):
            continue
        digits = re.sub(r"[^0-9Xx]", "", value)
        if len(digits) in (10, 13):
            candidates.append(digits)
    if not candidates:
        return None
    for candidate in candidates:
        if len(candidate) == 13:
            return candidate
    return candidates[0]


def pick_language(values: list) -> str | None:
    codes = []
    for value in values:
        if not isinstance(value, str):
            continue
        for part in re.split(r"[,/;]", value):
            part = part.strip().lower()
            if part:
                codes.append(part)
    if not codes:
        return None
    if "eng" in codes or "en" in codes:
        return "English"
    for code in codes:
        if code in LANGUAGE_MAP:
            return LANGUAGE_MAP[code]
    return None


def build_description(doc: dict, title: str, authors: list[str], subjects: list[str]) -> str:
    parts: list[str] = []
    sentence = first_sentence(doc)
    if sentence:
        parts.append(sentence)
    if subjects:
        parts.append("Topics covered include " + ", ".join(subjects[:8]) + ".")
    if not parts:
        suffix = f" by {', '.join(authors)}" if authors else ""
        return f"{title}{suffix}."
    description = " ".join(parts)
    if not description.endswith((".", "!", "?")):
        description += "."
    return description


def build_book(doc: dict, category: str) -> dict | None:
    title = clean_text(doc.get("title"))
    if not title:
        return None

    authors = []
    for raw in as_list(doc.get("author_name")):
        author = clean_text(raw)
        if author:
            authors.append(author)

    subjects: list[str] = []
    seen_subjects: set[str] = set()
    for raw in as_list(doc.get("subject")):
        subject = clean_subject(raw)
        if not subject:
            continue
        key = subject.lower()
        if key in seen_subjects:
            continue
        seen_subjects.add(key)
        subjects.append(subject)
        if len(subjects) >= 8:
            break

    # A single clean canonical category keeps the filter taxonomy manageable;
    # free-form subjects are retained separately for full-text search.
    categories = [category]

    key = doc.get("key")
    if isinstance(key, str) and key.startswith("/works/"):
        book_id = key.rsplit("/", 1)[-1]
    else:
        book_id = None

    isbn = pick_isbn(as_list(doc.get("isbn")))
    language = pick_language(as_list(doc.get("language"))) or "English"

    if not book_id:
        digest = hashlib.sha1(f"{title}|{'|'.join(authors)}".encode()).hexdigest()[:8]
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40]
        book_id = f"{slug}-{digest}" if slug else f"book-{digest}"

    cover_url = None
    cover_id = doc.get("cover_i")
    if isinstance(cover_id, int):
        cover_url = f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"

    external_url = f"https://openlibrary.org{key}" if isinstance(key, str) else None

    publishers = [
        p for p in (clean_text(x) for x in as_list(doc.get("publisher"))) if p
    ]

    year = doc.get("first_publish_year")
    publication_year = year if isinstance(year, int) and 1000 <= year <= 2100 else None

    return {
        "id": book_id,
        "title": title,
        "authors": authors,
        "publicationYear": publication_year,
        "description": build_description(doc, title, authors, subjects),
        "categories": categories,
        "subjects": subjects,
        "isbn": isbn,
        "publisher": publishers[0] if publishers else None,
        "language": language,
        "coverUrl": cover_url,
        "externalUrl": external_url,
    }


def fetch_page(session: requests.Session, query: str, page: int, limit: int) -> list[dict]:
    params = {
        "q": query,
        "page": page,
        "limit": limit,
        "fields": FIELDS,
        "language": "eng",
    }
    for attempt in range(3):
        try:
            response = session.get(SEARCH_URL, params=params, timeout=25)
            response.raise_for_status()
            return response.json().get("docs", [])
        except Exception as exc:  # noqa: BLE001 - retry on any network error
            if attempt == 2:
                print(f"  ! failed '{query}' page {page}: {exc}", file=sys.stderr)
                return []
            time.sleep(1.5 * (attempt + 1))
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch books from Open Library.")
    parser.add_argument("--target", type=int, default=800, help="maximum books to keep")
    parser.add_argument("--per-page", type=int, default=100, help="results per request")
    parser.add_argument("--passes", type=int, default=3, help="pagination passes")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data" / "books.json",
        help="output JSON path",
    )
    args = parser.parse_args()

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    books: list[dict] = []
    seen_ids: set[str] = set()
    seen_signatures: set[str] = set()

    # Spread the target across categories so the collection stays diverse
    # instead of being dominated by the first few (computer science) topics.
    quota = max(1, (args.target + len(SUBJECT_QUERIES) - 1) // len(SUBJECT_QUERIES))

    for query, category in SUBJECT_QUERIES:
        added = 0
        for page in range(1, args.passes + 1):
            if added >= quota or len(books) >= args.target:
                break
            docs = fetch_page(session, query, page, args.per_page)
            if not docs:
                break
            for doc in docs:
                if added >= quota or len(books) >= args.target:
                    break
                book = build_book(doc, category)
                if not book:
                    continue
                signature = (
                    re.sub(r"\s+", " ", book["title"].lower()).strip(),
                    (book["authors"][0].lower() if book["authors"] else ""),
                )
                if book["id"] in seen_ids or signature in seen_signatures:
                    continue
                seen_ids.add(book["id"])
                seen_signatures.add(signature)
                books.append(book)
                added += 1
            time.sleep(0.3)
        print(f"{category:<22} +{added:<3} total={len(books)}  ({query})")

    if not books:
        print("No books fetched; refusing to overwrite the dataset.", file=sys.stderr)
        return 1

    payload = {
        "source": "Open Library Search API",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(books),
        "books": books,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nWrote {len(books)} books to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
