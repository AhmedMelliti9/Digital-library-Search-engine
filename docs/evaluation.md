# IR Evaluation

This document describes how ranking quality is measured for the Digital Library
Search Engine and records the current results.

## Dataset

- **783 books** across **26 categories** (31 books per category, except
  `Data Science` with 8), collected from the Open Library Search API.
- All records are English in the committed dataset.
- No runtime network access: search reads `backend/data/books.json`.

## Relevance judgments

Hand-labeling qrels is impractical for a rotating dataset, so judgments are
derived deterministically from the corpus. Each of the 14 evaluation queries has
an explicit relevance rule:

| Type | Count | Example rule |
| --- | --- | --- |
| Author | 5 | author name contains `Asimov` |
| Category | 5 | category equals `Artificial Intelligence` (or title contains it) |
| Known-item title | 4 | title contains `surface detail` |

This keeps judgments reproducible as the dataset evolves, at the cost of not
capturing subjective topical relevance. Results should be read as an internal
ranking-quality check rather than a benchmark against human assessors.

The query set lives in `backend/app/evaluation/queries.py`.

## Metrics

Computed at cutoff **k = 10** over the top-ranked results:

- **Precision@k** — relevant documents in the top k, divided by k.
- **Recall@k** — relevant documents in the top k, divided by all relevant docs.
- **Average Precision (AP)** — mean of precision values at each relevant rank,
  divided by the total number of relevant documents.
- **nDCG@k** — discounted cumulative gain normalized by the ideal ordering,
  using binary relevance grades.
- **MAP** — mean of AP across queries.

Implementations are in `backend/app/evaluation/metrics.py` and covered by
`backend/tests/test_evaluation.py`.

## Current results (k = 10)

Mean scores across all 14 queries:

| Algorithm | P@10 | R@10 | MAP | nDCG@10 |
| --- | ---: | ---: | ---: | ---: |
| TF-IDF + cosine | 0.543 | 0.785 | 0.753 | 0.968 |
| BM25 | 0.550 | 0.793 | **0.790** | **0.993** |

Per-query Average Precision:

| Query | Relevant | TF-IDF AP | BM25 AP |
| --- | ---: | ---: | ---: |
| Author: Isaac Asimov | 8 | 1.000 | 1.000 |
| Author: Friedrich Nietzsche | 5 | 1.000 | 1.000 |
| Author: Brandon Sanderson | 5 | 1.000 | 1.000 |
| Author: Martha Wells | 4 | 1.000 | 1.000 |
| Author: Robert Jordan | 4 | 0.646 | **0.950** |
| Category: Artificial Intelligence | 34 | 0.294 | 0.294 |
| Category: Machine Learning | 34 | 0.294 | 0.294 |
| Category: Data Science | 8 | 0.661 | **0.875** |
| Category: Political Science | 31 | 0.323 | 0.323 |
| Category: Operating Systems | 31 | 0.323 | 0.323 |
| Title: Surface Detail | 1 | 1.000 | 1.000 |
| Title: Rogue Protocol | 1 | 1.000 | 1.000 |
| Title: Demon Seed | 1 | 1.000 | 1.000 |
| Title: A Thousand Brains | 1 | 1.000 | 1.000 |

## Observations

- **Known-item queries** are solved by both models: every title query returns the
  target document in the top 10 with AP = 1.0.
- **Author queries** are nearly perfect because the `authors` field is indexed
  with a higher weight. BM25 is clearly better on the one ambiguous case
  (Robert Jordan), where many co-authored or similarly described books compete.
- **Category queries** have 31–34 relevant documents, so recall at k = 10 is
  capped around 0.29–0.32 even when every returned result is relevant. Their low
  AP reflects this cutoff, not poor ranking.
- **BM25 wins overall** (MAP 0.790 vs 0.753) thanks to document-length
  normalization and term-frequency saturation. TF-IDF remains competitive and is
  kept as the classic baseline.
- The corpus is intentionally small and topically balanced. Coverage gaps exist:
  for example, there are no George Orwell books, so `orwell` returns nothing.

## Reproduce

From `backend/`:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate.py --k 10
.\.venv\Scripts\python.exe scripts\evaluate.py --algorithm bm25 --k 5
.\.venv\Scripts\python.exe -m pytest
```

## Limitations and future work

- Relevance judgments are rule-derived, not human-labeled; a click log or small
  manually judged set would enable more realistic evaluation.
- Add graded relevance and evaluate with larger cutoffs (e.g., k = 100).
- Explore field-level BM25F weighting and query-term synonym expansion.
- Expand the dataset beyond English and improve author/title normalization.
- Add spelling correction and "did you mean" suggestions for zero-result
  queries such as `orwell`.
