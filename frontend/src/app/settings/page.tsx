"use client";

import { useFavorites } from "@/hooks/useFavorites";
import { usePreferences } from "@/hooks/usePreferences";
import { useSearchHistory } from "@/hooks/useSearchHistory";
import { PAGE_SIZE_OPTIONS } from "@/types/preferences";
import type { Algorithm } from "@/types/book";

export default function SettingsPage() {
  const { preferences, update, reset, hydrated } = usePreferences();
  const { favorites } = useFavorites();
  const { history, clear: clearHistory } = useSearchHistory();

  if (!hydrated) {
    return (
      <div className="mx-auto w-full max-w-3xl px-4 py-10 sm:px-6">
        <div className="h-8 w-40 animate-pulse rounded bg-zinc-200" />
        <div className="mt-6 space-y-4">
          <div className="h-40 animate-pulse rounded-xl border border-zinc-200 bg-zinc-100" />
          <div className="h-40 animate-pulse rounded-xl border border-zinc-200 bg-zinc-100" />
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto w-full max-w-3xl px-4 py-10 sm:px-6">
      <h1 className="text-2xl font-semibold tracking-tight text-zinc-900">
        Settings
      </h1>
      <p className="mt-1 text-sm text-zinc-600">
        Preferences are stored in this browser only.
      </p>

      <section className="mt-6 rounded-xl border border-zinc-200 bg-white p-5 shadow-sm">
        <h2 className="text-sm font-semibold text-zinc-900">
          Search defaults
        </h2>
        <p className="mt-1 text-xs text-zinc-500">
          Used when a search link does not explicitly pick an algorithm.
        </p>

        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <label className="block">
            <span className="text-xs font-medium text-zinc-600">
              Default ranking
            </span>
            <select
              value={preferences.defaultAlgorithm}
              onChange={(event) =>
                update({
                  defaultAlgorithm: event.target.value as Algorithm,
                })
              }
              className="mt-1 w-full rounded-lg border border-zinc-300 bg-white px-2.5 py-2 text-sm text-zinc-900 outline-none focus:border-zinc-900"
            >
              <option value="bm25">BM25</option>
              <option value="tfidf">TF-IDF</option>
            </select>
          </label>

          <label className="block">
            <span className="text-xs font-medium text-zinc-600">
              Results per page
            </span>
            <select
              value={preferences.pageSize}
              onChange={(event) =>
                update({ pageSize: Number(event.target.value) })
              }
              className="mt-1 w-full rounded-lg border border-zinc-300 bg-white px-2.5 py-2 text-sm text-zinc-900 outline-none focus:border-zinc-900"
            >
              {PAGE_SIZE_OPTIONS.map((size) => (
                <option key={size} value={size}>
                  {size} per page
                </option>
              ))}
            </select>
          </label>
        </div>
      </section>

      <section className="mt-4 rounded-xl border border-zinc-200 bg-white p-5 shadow-sm">
        <h2 className="text-sm font-semibold text-zinc-900">
          Saved data
        </h2>
        <p className="mt-1 text-xs text-zinc-500">
          Favorites and search history never leave this device.
        </p>

        <dl className="mt-4 grid grid-cols-2 gap-3 text-sm">
          <div className="rounded-lg bg-zinc-50 px-3 py-2">
            <dt className="text-xs text-zinc-500">Favorites</dt>
            <dd className="text-lg font-semibold text-zinc-900">
              {favorites.length}
            </dd>
          </div>
          <div className="rounded-lg bg-zinc-50 px-3 py-2">
            <dt className="text-xs text-zinc-500">History entries</dt>
            <dd className="text-lg font-semibold text-zinc-900">
              {history.length}
            </dd>
          </div>
        </dl>

        <div className="mt-4 flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => {
              if (
                window.confirm(
                  "Clear search history? This cannot be undone.",
                )
              ) {
                clearHistory();
              }
            }}
            disabled={history.length === 0}
            className="rounded-lg border border-zinc-300 px-4 py-2 text-sm font-medium text-zinc-700 transition-colors hover:bg-zinc-100 disabled:cursor-not-allowed disabled:opacity-40"
          >
            Clear history
          </button>
          <button
            type="button"
            onClick={() => {
              if (
                window.confirm(
                  "Reset preferences to their defaults?",
                )
              ) {
                reset();
              }
            }}
            className="rounded-lg border border-zinc-300 px-4 py-2 text-sm font-medium text-zinc-700 transition-colors hover:bg-zinc-100"
          >
            Reset preferences
          </button>
        </div>
      </section>
    </div>
  );
}
