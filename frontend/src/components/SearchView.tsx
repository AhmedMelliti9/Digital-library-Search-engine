"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useCallback } from "react";
import AlgorithmToggle from "@/components/AlgorithmToggle";
import BookGrid from "@/components/BookGrid";
import EmptyState from "@/components/EmptyState";
import FilterPanel, { type FilterValues } from "@/components/FilterPanel";
import LoadingGrid from "@/components/LoadingGrid";
import Pagination from "@/components/Pagination";
import SearchBar from "@/components/SearchBar";
import SortSelect from "@/components/SortSelect";
import { useAsync } from "@/hooks/useAsync";
import { usePreferences } from "@/hooks/usePreferences";
import { getFilters, searchBooks } from "@/services/api";
import type { Algorithm, SortOption } from "@/types/book";

const ALGORITHM_LABELS: Record<Algorithm, string> = {
  bm25: "BM25",
  tfidf: "TF-IDF",
};

const SORT_LABELS: Record<SortOption, string> = {
  relevance: "relevance",
  newest: "newest first",
  oldest: "oldest first",
  alphabetical: "title A–Z",
};

function parseAlgorithm(value: string | null): Algorithm {
  return value === "tfidf" ? "tfidf" : "bm25";
}

function parseSort(value: string | null): SortOption {
  if (value === "newest" || value === "oldest" || value === "alphabetical") {
    return value;
  }
  return "relevance";
}

type Patch = Record<string, string | number | undefined>;

export default function SearchView() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { preferences } = usePreferences();

  const q = (searchParams.get("q") ?? "").trim();
  const algorithm = searchParams.has("algorithm")
    ? parseAlgorithm(searchParams.get("algorithm"))
    : preferences.defaultAlgorithm;
  const sort = parseSort(searchParams.get("sort"));
  const page = Math.max(1, Number(searchParams.get("page") ?? "1") || 1);
  const author = searchParams.get("author") ?? "";
  const category = searchParams.get("category") ?? "";
  const language = searchParams.get("language") ?? "";
  const yearFrom = searchParams.get("year_from") ?? "";
  const yearTo = searchParams.get("year_to") ?? "";
  const limit = preferences.pageSize;

  const results = useAsync(
    (signal) =>
      q
        ? searchBooks(
            {
              q,
              algorithm,
              page,
              limit,
              author,
              category,
              language,
              year_from: yearFrom,
              year_to: yearTo,
              sort,
            },
            signal,
          )
        : Promise.resolve(null),
    [q, algorithm, page, author, category, language, yearFrom, yearTo, sort, limit],
  );

  const filters = useAsync((signal) => getFilters(signal), []);

  const update = useCallback(
    (patch: Patch) => {
      const params = new URLSearchParams(searchParams.toString());
      for (const [key, value] of Object.entries(patch)) {
        if (value === undefined || value === "" || value === null) {
          params.delete(key);
        } else {
          params.set(key, String(value));
        }
      }
      const suffix = params.toString();
      router.push(suffix ? `/search?${suffix}` : "/search");
    },
    [router, searchParams],
  );

  const filterValues: FilterValues = {
    author,
    category,
    language,
    yearFrom,
    yearTo,
  };
  const hasFilters = Boolean(author || category || language || yearFrom || yearTo);

  const totalPages = results.data
    ? Math.max(1, Math.ceil(results.data.total_results / limit))
    : 1;

  function applyFilters(values: FilterValues) {
    update({
      author: values.author,
      category: values.category,
      language: values.language,
      year_from: values.yearFrom,
      year_to: values.yearTo,
      page: 1,
    });
  }

  function clearFilters() {
    update({
      author: "",
      category: "",
      language: "",
      year_from: "",
      year_to: "",
      page: 1,
    });
  }

  return (
    <div className="mx-auto w-full max-w-6xl px-4 py-6 sm:px-6">
      <SearchBar key={q || "empty"} initialQuery={q} autoFocus={!q} />

      <div className="mt-5 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-zinc-900">
            {q
              ? results.loading
                ? `Searching for “${q}”…`
                : results.data
                  ? `${results.data.total_results} result${
                      results.data.total_results === 1 ? "" : "s"
                    } for “${q}”`
                  : `Results for “${q}”`
              : "Search the library"}
          </h1>
          {q && (
            <p className="mt-1 text-xs text-zinc-500">
              Ranked with {ALGORITHM_LABELS[algorithm]} · sorted by{" "}
              {SORT_LABELS[sort]}
            </p>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <AlgorithmToggle
            value={algorithm}
            onChange={(value) => update({ algorithm: value, page: 1 })}
          />
          <SortSelect
            value={sort}
            onChange={(value) => update({ sort: value, page: 1 })}
          />
        </div>
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-[260px_1fr]">
        <aside>
          <FilterPanel
            options={filters.data}
            values={filterValues}
            onApply={applyFilters}
            onClear={clearFilters}
          />
        </aside>

        <section>
          {!q && (
            <EmptyState
              title="Start with a search"
              description="Enter a keyword, title, author, or subject above. Results are ranked with BM25 by default, and you can switch to TF-IDF."
            >
              <p className="mt-4 text-xs text-zinc-400">
                Try “science fiction”, “Orwell”, or “philosophy”.
              </p>
            </EmptyState>
          )}

          {q && results.error && (
            <EmptyState
              title="Could not reach the search service"
              description={`${results.error}. Make sure the backend is running at the configured API base URL.`}
              actionLabel="Back home"
              actionHref="/"
            />
          )}

          {q && !results.error && results.loading && (
            <LoadingGrid count={8} />
          )}

          {q &&
            !results.error &&
            !results.loading &&
            results.data &&
            results.data.total_results === 0 && (
              <EmptyState
                title={`No results for “${q}”`}
                description="Try different keywords, check the spelling, or remove some filters."
              >
                {hasFilters && (
                  <button
                    type="button"
                    onClick={clearFilters}
                    className="mt-6 rounded-lg border border-zinc-300 px-5 py-2 text-sm font-medium text-zinc-700 transition-colors hover:bg-zinc-100"
                  >
                    Clear filters
                  </button>
                )}
              </EmptyState>
            )}

          {q &&
            !results.error &&
            !results.loading &&
            results.data &&
            results.data.total_results > 0 && (
              <>
                <BookGrid books={results.data.results} showScore />
                <Pagination
                  page={page}
                  totalPages={totalPages}
                  onPage={(next) => update({ page: next })}
                />
              </>
            )}

          {q &&
            !results.error &&
            !results.loading &&
            !results.data && (
              <EmptyState
                title="No results"
                description="The search service returned no data. Please try again."
                actionLabel="Back home"
                actionHref="/"
              />
            )}
        </section>
      </div>

      <p className="mt-10 text-center text-xs text-zinc-400">
        Looking for something specific?{" "}
        <Link href="/favorites" className="underline hover:text-zinc-600">
          Check your favorites
        </Link>
        .
      </p>
    </div>
  );
}
