"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import FavoriteButton from "@/components/FavoriteButton";
import type { Book } from "@/types/book";
import { formatAuthors, formatYear, initials, truncate } from "@/utils/format";

interface BookCardProps {
  book: Book;
  score?: number;
}

export default function BookCard({ book, score }: BookCardProps) {
  const [coverFailed, setCoverFailed] = useState(false);
  const showCover = Boolean(book.coverUrl) && !coverFailed;

  return (
    <article className="flex h-full flex-col overflow-hidden rounded-xl border border-zinc-200 bg-white shadow-sm transition-shadow hover:shadow-md">
      <Link
        href={`/books/${book.id}`}
        className="relative block aspect-[2/3] w-full overflow-hidden bg-zinc-100"
      >
        {showCover ? (
          <Image
            src={book.coverUrl as string}
            alt={`Cover of ${book.title}`}
            fill
            sizes="(max-width: 640px) 50vw, (max-width: 1024px) 33vw, 240px"
            className="object-cover"
            unoptimized
            onError={() => setCoverFailed(true)}
          />
        ) : (
          <span className="flex h-full w-full items-center justify-center bg-gradient-to-br from-zinc-200 to-zinc-300 text-3xl font-semibold text-zinc-500">
            {initials(book.title)}
          </span>
        )}
        {typeof score === "number" && (
          <span className="absolute left-2 top-2 rounded-full bg-zinc-900/85 px-2 py-1 text-[11px] font-medium text-white">
            score {score.toFixed(3)}
          </span>
        )}
      </Link>

      <div className="flex flex-1 flex-col gap-2 p-4">
        <div className="flex items-start justify-between gap-2">
          <Link
            href={`/books/${book.id}`}
            className="line-clamp-2 text-sm font-semibold leading-snug text-zinc-900 hover:underline"
          >
            {book.title}
          </Link>
          <FavoriteButton bookId={book.id} />
        </div>

        <p className="text-xs text-zinc-600">{formatAuthors(book.authors)}</p>

        <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-zinc-500">
          <span>{formatYear(book.publicationYear)}</span>
          {book.categories[0] && (
            <>
              <span aria-hidden="true">•</span>
              <span className="rounded-full bg-zinc-100 px-2 py-0.5 text-zinc-700">
                {book.categories[0]}
              </span>
            </>
          )}
        </div>

        {book.description && (
          <p className="line-clamp-3 text-xs leading-relaxed text-zinc-600">
            {truncate(book.description, 200)}
          </p>
        )}

        <Link
          href={`/books/${book.id}`}
          className="mt-auto pt-2 text-xs font-medium text-zinc-900 hover:underline"
        >
          View details →
        </Link>
      </div>
    </article>
  );
}
