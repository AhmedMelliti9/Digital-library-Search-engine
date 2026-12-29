from __future__ import annotations

import math

from app.evaluation.metrics import (
    average_precision,
    evaluate_ranking,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)


def test_precision_at_k() -> None:
    ranked = ["a", "b", "c", "d"]
    relevant = {"a", "c"}
    assert precision_at_k(ranked, relevant, 1) == 1.0
    assert precision_at_k(ranked, relevant, 2) == 0.5
    assert precision_at_k(ranked, relevant, 4) == 0.5
    assert precision_at_k(ranked, relevant, 0) == 0.0


def test_recall_at_k() -> None:
    ranked = ["a", "b", "c", "d"]
    relevant = {"a", "c", "e"}
    assert recall_at_k(ranked, relevant, 2) == 1 / 3
    assert recall_at_k(ranked, relevant, 4) == 2 / 3
    assert recall_at_k(ranked, set(), 4) == 0.0


def test_average_precision() -> None:
    ranked = ["a", "b", "c", "d"]
    relevant = {"a", "c"}
    expected = (1 / 1 + 2 / 3) / 2
    assert math.isclose(average_precision(ranked, relevant), expected)
    assert average_precision(ranked, set()) == 0.0


def test_ndcg_at_k() -> None:
    ranked = ["a", "x", "c"]
    relevance = {"a": 1.0, "c": 1.0}
    dcg = 1 / math.log2(2) + 0 + 1 / math.log2(4)
    idcg = 1 / math.log2(2) + 1 / math.log2(3)
    assert math.isclose(
        ndcg_at_k(ranked, relevance, 3), dcg / idcg, rel_tol=1e-9
    )
    assert ndcg_at_k(ranked, {}, 3) == 0.0
    assert ndcg_at_k(ranked, relevance, 0) == 0.0


def test_evaluate_ranking_combines_metrics() -> None:
    ranked = ["a", "b", "c"]
    relevance = {"a": 1.0, "c": 1.0}
    result = evaluate_ranking(ranked, relevance, k=3)
    assert set(result) == {"precision", "recall", "average_precision", "ndcg"}
    assert math.isclose(result["precision"], 2 / 3)
    assert math.isclose(result["recall"], 1.0)
    assert math.isclose(result["average_precision"], (1 + 2 / 3) / 2)
