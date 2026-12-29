"use client";

import Link from "next/link";
import EmptyState from "@/components/EmptyState";
import { useSearchHistory } from "@/hooks/useSearchHistory";

export default function HistoryPage() {
  const { history, clear, hydrated } = useSearchHistory();

  return (
    <div className="mx-auto w-full max-w-3xl px-4 py-10 sm:px-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold tracking-tight text-zinc-900">
          Search history
        </h1>
        {hydrated && history.length > 0 && (
          <button
            type="button"
            onClick={clear}
            className="rounded-lg border border-zinc-300 px-3 py-1.5 text-xs font-medium text-zinc-700 transition-colors hover:bg-zinc-100"
          >
            Clear history
          </button>
        )}
      </div>
      <p className="mt-1 text-sm text-zinc-600">
        Your recent searches, stored only on this device.
      </p>

      <div className="mt-6">
        {!hydrated && (
          <div className="space-y-2">
            {Array.from({ length: 5 }).map((_, index) => (
              <div
                key={index}
                className="h-10 animate-pulse rounded-lg border border-zinc-200 bg-zinc-100"
              />
            ))}
          </div>
        )}

        {hydrated && history.length === 0 && (
          <EmptyState
            title="No search history yet"
            description="Searches you run will appear here so you can revisit them quickly."
            actionLabel="Start searching"
            actionHref="/search"
          />
        )}

        {hydrated && history.length > 0 && (
          <ul className="space-y-2">
            {history.map((query) => (
              <li key={query}>
                <Link
                  href={`/search?q=${encodeURIComponent(query)}`}
                  className="flex items-center justify-between rounded-lg border border-zinc-200 bg-white px-4 py-3 text-sm text-zinc-800 shadow-sm transition-colors hover:border-zinc-300 hover:bg-zinc-50"
                >
                  <span className="truncate">{query}</span>
                  <span className="ml-3 shrink-0 text-xs text-zinc-400">
                    Search →
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
