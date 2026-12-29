"use client";

import Link from "next/link";
import BookGrid from "@/components/BookGrid";
import LoadingGrid from "@/components/LoadingGrid";
import SearchBar from "@/components/SearchBar";
import { useAsync } from "@/hooks/useAsync";
import { getBooks, getCategories } from "@/services/api";

const suggestions = ["Science fiction", "Orwell", "History", "Philosophy"];

export default function Home() {
  const categories = useAsync((signal) => getCategories(signal), []);
  const featured = useAsync((signal) => getBooks(1, 8, signal), []);

  const totalBooks = featured.data?.total;

  return (
    <div className="flex-1">
      <section className="border-b border-zinc-200 bg-gradient-to-b from-zinc-50 to-white">
        <div className="mx-auto w-full max-w-4xl px-4 py-16 text-center sm:px-6 sm:py-20">
          <p className="text-xs font-medium uppercase tracking-[0.2em] text-zinc-500">
            Information Retrieval
          </p>
          <h1 className="mt-3 text-3xl font-semibold tracking-tight text-zinc-900 sm:text-5xl">
            Find your next book in the digital library
          </h1>
          <p className="mx-auto mt-4 max-w-2xl text-base text-zinc-600">
            Search {totalBooks ? `${totalBooks} books` : "the catalogue"} by
            keyword, title, author, or subject. Results are ranked with TF-IDF
            and BM25.
          </p>

          <div className="mx-auto mt-8 max-w-2xl">
            <SearchBar size="lg" autoFocus />
          </div>

          <div className="mt-4 flex flex-wrap items-center justify-center gap-2 text-xs">
            <span className="text-zinc-400">Try:</span>
            {suggestions.map((suggestion) => (
              <Link
                key={suggestion}
                href={`/search?q=${encodeURIComponent(suggestion)}`}
                className="rounded-full border border-zinc-200 bg-white px-3 py-1 font-medium text-zinc-600 transition-colors hover:border-zinc-300 hover:text-zinc-900"
              >
                {suggestion}
              </Link>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 py-10 sm:px-6">
        <div className="flex items-baseline justify-between">
          <h2 className="text-lg font-semibold tracking-tight text-zinc-900">
            Browse by category
          </h2>
          <p className="text-xs text-zinc-400">
            {categories.data
              ? `${categories.data.length} categories`
              : "Loading…"}
          </p>
        </div>

        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
          {categories.loading &&
            Array.from({ length: 8 }).map((_, index) => (
              <div
                key={index}
                className="h-16 animate-pulse rounded-xl border border-zinc-200 bg-zinc-100"
              />
            ))}

          {categories.data?.slice(0, 8).map((item) => (
            <Link
              key={item.category}
              href={`/search?q=${encodeURIComponent(item.category)}`}
              className="flex flex-col justify-between rounded-xl border border-zinc-200 bg-white px-4 py-3 shadow-sm transition-colors hover:border-zinc-300 hover:bg-zinc-50"
            >
              <span className="line-clamp-1 text-sm font-medium text-zinc-900">
                {item.category}
              </span>
              <span className="mt-1 text-xs text-zinc-500">
                {item.count} book{item.count === 1 ? "" : "s"}
              </span>
            </Link>
          ))}
        </div>

        {categories.error && (
          <p className="mt-3 text-xs text-rose-600">
            Could not load categories: {categories.error}
          </p>
        )}
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 pb-14 sm:px-6">
        <div className="flex items-baseline justify-between">
          <h2 className="text-lg font-semibold tracking-tight text-zinc-900">
            Featured books
          </h2>
          <Link
            href="/search?q=the"
            className="text-xs font-medium text-zinc-600 hover:text-zinc-900 hover:underline"
          >
            Search the catalogue →
          </Link>
        </div>

        <div className="mt-4">
          {featured.loading && <LoadingGrid count={8} />}
          {featured.error && (
            <p className="text-sm text-rose-600">
              Could not load books: {featured.error}. Make sure the backend is
              running.
            </p>
          )}
          {featured.data && featured.data.results.length > 0 && (
            <BookGrid books={featured.data.results} />
          )}
        </div>
      </section>
    </div>
  );
}
