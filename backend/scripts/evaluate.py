"""Offline IR evaluation for the Digital Library search engine.

Usage (from the backend directory):
    python scripts/evaluate.py --k 10
    python scripts/evaluate.py --algorithm bm25

Relevance judgments come from ``app.evaluation.queries`` (author, category, and
title rules). The script reports Precision@k, Recall@k, Average Precision, and
nDCG@k for each algorithm, plus the Mean Average Precision (MAP).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.evaluation.metrics import evaluate_ranking
from app.evaluation.queries import QUERIES, QueryCase
from app.search_engine.ranking import SearchEngine
from app.services.dataset import load_dataset

ALGORITHMS = ("tfidf", "bm25")


def build_relevance(engine: SearchEngine, case: QueryCase) -> dict[str, float]:
    return {
        book.id: 1.0 for book in engine.books if case.predicate(book)
    }


def run_algorithm(
    engine: SearchEngine, algorithm: str, k: int
) -> list[tuple[QueryCase, int, dict[str, float]]]:
    rows: list[tuple[QueryCase, int, dict[str, float]]] = []
    for case in QUERIES:
        relevance = build_relevance(engine, case)
        results = engine.search(case.query, algorithm=algorithm, limit=k)
        ranked_ids = [hit.book.id for hit in results.hits]
        metrics = evaluate_ranking(ranked_ids, relevance, k)
        rows.append((case, len(relevance), metrics))
    return rows


def print_table(
    algorithm: str,
    rows: list[tuple[QueryCase, int, dict[str, float]]],
    k: int,
) -> float:
    print(f"\n=== {algorithm.upper()} (k={k}) ===")
    print(
        f"{'Query':<28}{'Rel':>4}  {'P@k':>6}{'R@k':>7}"
        f"{'AP':>7}{'nDCG@k':>8}"
    )
    print("-" * 65)
    for case, relevant_count, metrics in rows:
        label = case.label[:27]
        print(
            f"{label:<28}{relevant_count:>4}  "
            f"{metrics['precision']:>6.3f}"
            f"{metrics['recall']:>7.3f}"
            f"{metrics['average_precision']:>7.3f}"
            f"{metrics['ndcg']:>8.3f}"
        )
    print("-" * 65)

    def mean(key: str) -> float:
        return sum(metrics[key] for _, _, metrics in rows) / len(rows)

    print(
        f"{'Mean':<28}{'':>4}  "
        f"{mean('precision'):>6.3f}"
        f"{mean('recall'):>7.3f}"
        f"{mean('average_precision'):>7.3f}"
        f"{mean('ndcg'):>8.3f}"
    )
    return mean("average_precision")


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate IR ranking quality.")
    parser.add_argument(
        "--k", type=int, default=10, help="cutoff for P@k, R@k and nDCG@k"
    )
    parser.add_argument(
        "--algorithm",
        choices=(*ALGORITHMS, "both"),
        default="both",
        help="ranking algorithm to evaluate",
    )
    args = parser.parse_args()

    if args.k <= 0:
        parser.error("--k must be greater than zero")

    dataset = load_dataset()
    engine = SearchEngine(dataset.books)

    print(
        f"Evaluated {len(QUERIES)} queries over {len(dataset)} documents "
        f"(k={args.k})"
    )
    missing = [
        case.label
        for case in QUERIES
        if not build_relevance(engine, case)
    ]
    if missing:
        print("Warning: queries with no relevant documents:", ", ".join(missing))

    algorithms = ALGORITHMS if args.algorithm == "both" else (args.algorithm,)
    summary: dict[str, float] = {}
    for algorithm in algorithms:
        rows = run_algorithm(engine, algorithm, args.k)
        summary[algorithm] = print_table(algorithm, rows, args.k)

    if len(summary) > 1:
        best = max(summary, key=summary.get)
        print("\nMAP comparison")
        for algorithm, map_score in summary.items():
            print(f"  {algorithm.upper():<6} MAP = {map_score:.3f}")
        print(f"  Best: {best.upper()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
