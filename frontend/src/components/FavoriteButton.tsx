"use client";

import { useFavorites } from "@/hooks/useFavorites";

interface FavoriteButtonProps {
  bookId: string;
  className?: string;
}

export default function FavoriteButton({
  bookId,
  className = "",
}: FavoriteButtonProps) {
  const { isFavorite, toggle, hydrated } = useFavorites();
  const active = hydrated && isFavorite(bookId);

  return (
    <button
      type="button"
      onClick={() => toggle(bookId)}
      aria-pressed={active}
      aria-label={active ? "Remove from favorites" : "Add to favorites"}
      title={active ? "Remove from favorites" : "Add to favorites"}
      className={`inline-flex items-center justify-center rounded-full border p-2 transition-colors ${
        active
          ? "border-rose-200 bg-rose-50 text-rose-600"
          : "border-zinc-200 bg-white text-zinc-400 hover:border-zinc-300 hover:text-rose-500"
      } ${className}`}
    >
      <svg
        viewBox="0 0 24 24"
        className="h-4 w-4"
        fill={active ? "currentColor" : "none"}
        stroke="currentColor"
        strokeWidth={2}
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
      >
        <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" />
      </svg>
    </button>
  );
}
