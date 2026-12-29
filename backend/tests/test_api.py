from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["documents"] > 0
    assert body["index_ready"] is True
    assert body["algorithms"] == ["tfidf", "bm25"]


def test_list_books_default_pagination(client):
    response = client.get("/api/books")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] > 0
    assert body["page"] == 1
    assert 0 < len(body["results"]) <= body["limit"]
    first = body["results"][0]
    assert {"id", "title", "authors", "publicationYear", "categories"} <= first.keys()


def test_list_books_pagination(client):
    page1 = client.get("/api/books", params={"page": 1, "limit": 5}).json()
    page2 = client.get("/api/books", params={"page": 2, "limit": 5}).json()
    ids1 = {book["id"] for book in page1["results"]}
    ids2 = {book["id"] for book in page2["results"]}
    assert ids1.isdisjoint(ids2)
    assert page1["total"] == page2["total"]


def test_list_books_rejects_bad_pagination(client):
    assert client.get("/api/books", params={"page": 0}).status_code == 422
    assert client.get("/api/books", params={"limit": 1000}).status_code == 422


def test_book_detail(client):
    listing = client.get("/api/books", params={"limit": 1}).json()
    book_id = listing["results"][0]["id"]
    response = client.get(f"/api/books/{book_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == book_id
    assert "coverUrl" in body and "externalUrl" in body


def test_book_detail_missing_returns_404(client):
    response = client.get("/api/books/does-not-exist")
    assert response.status_code == 404


def test_search_basic(client):
    response = client.get("/api/search", params={"q": "artificial intelligence"})
    assert response.status_code == 200
    body = response.json()
    assert body["query"] == "artificial intelligence"
    assert body["algorithm"] == "bm25"
    assert body["total_results"] > 0
    assert body["results"]
    scores = [item["relevanceScore"] for item in body["results"]]
    assert scores == sorted(scores, reverse=True)
    assert all(score > 0 for score in scores)
    assert "publicationYear" in body["results"][0]


def test_search_algorithm_switch(client):
    tfidf = client.get("/api/search", params={"q": "machine learning", "algorithm": "tfidf"}).json()
    bm25 = client.get("/api/search", params={"q": "machine learning", "algorithm": "bm25"}).json()
    assert tfidf["algorithm"] == "tfidf"
    assert bm25["algorithm"] == "bm25"
    assert tfidf["total_results"] == bm25["total_results"]


def test_search_rejects_invalid_algorithm(client):
    response = client.get("/api/search", params={"q": "ai", "algorithm": "lsi"})
    assert response.status_code == 422


def test_search_rejects_empty_and_blank_queries(client):
    assert client.get("/api/search", params={"q": ""}).status_code == 422
    assert client.get("/api/search", params={"q": "   "}).status_code == 422
    assert client.get("/api/search").status_code == 422


def test_search_rejects_invalid_year_range(client):
    response = client.get(
        "/api/search", params={"q": "ai", "year_from": 2020, "year_to": 1990}
    )
    assert response.status_code == 422


def test_search_category_filter(client):
    body = client.get(
        "/api/search",
        params={"q": "artificial intelligence", "category": "Artificial Intelligence"},
    ).json()
    assert body["total_results"] > 0
    assert all(
        "Artificial Intelligence" in item["categories"] for item in body["results"]
    )


def test_search_language_and_year_filters(client):
    body = client.get(
        "/api/search",
        params={
            "q": "machine learning",
            "language": "English",
            "year_from": 2000,
            "year_to": 2025,
        },
    ).json()
    for item in body["results"]:
        assert item["language"] == "English"
        assert item["publicationYear"] is not None
        assert 2000 <= item["publicationYear"] <= 2025


def test_search_sort_newest(client):
    body = client.get(
        "/api/search", params={"q": "artificial intelligence", "sort": "newest", "limit": 10}
    ).json()
    years = [item["publicationYear"] for item in body["results"] if item["publicationYear"]]
    assert years == sorted(years, reverse=True)


def test_search_pagination(client):
    page1 = client.get("/api/search", params={"q": "learning", "limit": 5, "page": 1}).json()
    page2 = client.get("/api/search", params={"q": "learning", "limit": 5, "page": 2}).json()
    assert page1["total_results"] == page2["total_results"]
    ids1 = {item["id"] for item in page1["results"]}
    ids2 = {item["id"] for item in page2["results"]}
    assert ids1.isdisjoint(ids2)

    far = client.get("/api/search", params={"q": "learning", "limit": 5, "page": 9999}).json()
    assert far["results"] == []
    assert far["total_results"] > 0


def test_categories(client):
    response = client.get("/api/categories")
    assert response.status_code == 200
    body = response.json()
    assert body
    names = {item["category"] for item in body}
    assert "Artificial Intelligence" in names
    assert all(item["count"] > 0 for item in body)


def test_filters_metadata(client):
    body = client.get("/api/filters").json()
    assert body["categories"]
    assert body["languages"] == ["English"]
    assert body["publishers"]
    assert body["year_min"] <= body["year_max"]
