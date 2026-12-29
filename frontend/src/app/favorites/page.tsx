"use client";

import BookGrid from "@/components/BookGrid";
import EmptyState from "@/components/EmptyState";
import LoadingGrid from "@/components/LoadingGrid";
import { useAsync } from "@/hooks/useAsync";
import { useFavorites } from "@/hooks/useFavorites";
import { getBook } from "@/services/api";
import type { Book } from "@/types/book";

export default function FavoritesPage() {
  const { favorites, hydrated } = useFavorites();
  const key = favorites.join(",");

  const books = useAsync(
    async (signal) => {
      const loaded = await Promise.all(
        favorites.map((id) => getBook(id, signal).catch(() => null)),
      );
      return loaded.filter((book): book is Book => book !== null);
    },
    [key],
  );

  return (
    <div className="mx-auto w-full max-w-6xl px-4 py-10 sm:px-6">
      <div className="flex items-baseline justify-between">
        <h1 className="text-2xl font-semibold tracking-tight text-zinc-900">
          Favorites
        </h1>
        <p className="text-xs text-zinc-500">
          {hydrated ? `${favorites.length} saved` : "Loading…"}
        </p>
      </div>
      <p className="mt-1 text-sm text-zinc-600">
        Books you saved on this device.
      </p>

      <div className="mt-6">
        {!hydrated && <LoadingGrid count={4} />}

        {hydrated && favorites.length === 0 && (
          <EmptyState
            title="No favorites yet"
            description="Tap the heart on any book to save it here for later."
            actionLabel="Start searching"
            actionHref="/search"
          />
        )}

        {hydrated && favorites.length > 0 && books.loading && (
          <LoadingGrid count={favorites.length} />
        )}

        {hydrated && favorites.length > 0 && books.error && (
          <EmptyState
            title="Could not load your favorites"
            description={`${books.error}. Make sure the backend is running.`}
            actionLabel="Back home"
            actionHref="/"
          />
        )}

        {hydrated &&
          favorites.length > 0 &&
          !books.loading &&
          !books.error &&
          books.data &&
          books.data.length > 0 && <BookGrid books={books.data} />}

        {hydrated &&
          favorites.length > 0 &&
          !books.loading &&
          !books.error &&
          books.data &&
          books.data.length === 0 && (
            <EmptyState
              title="Saved books are unavailable"
              description="The books in your favorites could not be loaded from the library. They may have been removed."
              actionLabel="Find new books"
              actionHref="/search"
            />
          )}
      </div>
    </div>
  );
}
