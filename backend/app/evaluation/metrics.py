"""Standard information-retrieval evaluation metrics.

All functions take a ranked list of document ids and either a set of relevant
ids (binary) or a mapping of id -> graded relevance. They are deliberately
dependency-free so they can be unit tested and reused by the evaluation script.
"""

from __future__ import annotations

import math
from typing import Mapping, Sequence


def precision_at_k(
    ranked_ids: Sequence[str], relevant_ids: set[str], k: int
) -> float:
    """Fraction of the top ``k`` results that are relevant."""
    if k <= 0:
        return 0.0
    top = ranked_ids[:k]
    hits = sum(1 for doc_id in top if doc_id in relevant_ids)
    return hits / k


def recall_at_k(
    ranked_ids: Sequence[str], relevant_ids: set[str], k: int
) -> float:
    """Fraction of all relevant documents retrieved within the top ``k``."""
    if k <= 0 or not relevant_ids:
        return 0.0
    top = ranked_ids[:k]
    hits = sum(1 for doc_id in top if doc_id in relevant_ids)
    return hits / len(relevant_ids)


def average_precision(
    ranked_ids: Sequence[str], relevant_ids: set[str]
) -> float:
    """Average of precision values at each relevant document's rank."""
    if not relevant_ids:
        return 0.0
    hits = 0
    total = 0.0
    for rank, doc_id in enumerate(ranked_ids, start=1):
        if doc_id in relevant_ids:
            hits += 1
            total += hits / rank
    return total / len(relevant_ids)


def _dcg(gains: Sequence[float]) -> float:
    return sum(gain / math.log2(index + 2) for index, gain in enumerate(gains))


def ndcg_at_k(
    ranked_ids: Sequence[str],
    relevance: Mapping[str, float],
    k: int,
) -> float:
    """Normalized discounted cumulative gain using graded relevance grades."""
    if k <= 0 or not relevance:
        return 0.0
    gains = [relevance.get(doc_id, 0.0) for doc_id in ranked_ids[:k]]
    dcg = _dcg(gains)
    ideal = sorted(relevance.values(), reverse=True)[:k]
    idcg = _dcg(ideal)
    if idcg == 0.0:
        return 0.0
    return dcg / idcg


def evaluate_ranking(
    ranked_ids: Sequence[str],
    relevance: Mapping[str, float],
    k: int = 10,
) -> dict[str, float]:
    """Compute precision, recall, average precision, and nDCG at ``k``."""
    relevant_ids = {doc_id for doc_id, grade in relevance.items() if grade > 0}
    return {
        "precision": precision_at_k(ranked_ids, relevant_ids, k),
        "recall": recall_at_k(ranked_ids, relevant_ids, k),
        "average_precision": average_precision(ranked_ids, relevant_ids),
        "ndcg": ndcg_at_k(ranked_ids, relevance, k),
    }
