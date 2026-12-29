"use client";

import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import EmptyState from "@/components/EmptyState";
import FavoriteButton from "@/components/FavoriteButton";
import { useAsync } from "@/hooks/useAsync";
import { getBook } from "@/services/api";
import { formatAuthors, formatYear, initials } from "@/utils/format";

export default function BookDetails({ id }: { id: string }) {
  const router = useRouter();
  const [coverFailed, setCoverFailed] = useState(false);
  const book = useAsync((signal) => getBook(id, signal), [id]);

  if (book.loading) {
    return (
      <div className="mx-auto w-full max-w-5xl px-4 py-10 sm:px-6">
        <div className="grid animate-pulse gap-8 md:grid-cols-[240px_1fr]">
          <div className="aspect-[2/3] w-full rounded-xl bg-zinc-200" />
          <div className="space-y-3">
            <div className="h-6 w-2/3 rounded bg-zinc-200" />
            <div className="h-4 w-1/3 rounded bg-zinc-100" />
            <div className="h-3 w-full rounded bg-zinc-100" />
            <div className="h-3 w-5/6 rounded bg-zinc-100" />
          </div>
        </div>
      </div>
    );
  }

  if (book.error || !book.data) {
    return (
      <div className="mx-auto w-full max-w-5xl px-4 py-10 sm:px-6">
        <EmptyState
          title="Book not found"
          description={
            book.error ?? "We could not find this book in the library."
          }
          actionLabel="Back to search"
          actionHref="/search"
        />
      </div>
    );
  }

  const data = book.data;
  const showCover = Boolean(data.coverUrl) && !coverFailed;

  return (
    <div className="mx-auto w-full max-w-5xl px-4 py-8 sm:px-6">
      <button
        type="button"
        onClick={() => router.back()}
        className="text-sm font-medium text-zinc-600 transition-colors hover:text-zinc-900"
      >
        ← Back
      </button>

      <div className="mt-6 grid gap-8 md:grid-cols-[240px_1fr]">
        <div>
          <div className="relative aspect-[2/3] w-full overflow-hidden rounded-xl border border-zinc-200 bg-zinc-100 shadow-sm">
            {showCover ? (
              <Image
                src={data.coverUrl as string}
                alt={`Cover of ${data.title}`}
                fill
                sizes="240px"
                className="object-cover"
                unoptimized
                onError={() => setCoverFailed(true)}
              />
            ) : (
              <span className="flex h-full w-full items-center justify-center bg-gradient-to-br from-zinc-200 to-zinc-300 text-5xl font-semibold text-zinc-500">
                {initials(data.title)}
              </span>
            )}
          </div>
          <div className="mt-3 flex items-center justify-between rounded-xl border border-zinc-200 bg-white px-3 py-2">
            <span className="text-xs text-zinc-500">Save for later</span>
            <FavoriteButton bookId={data.id} />
          </div>
        </div>

        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-zinc-900 sm:text-3xl">
            {data.title}
          </h1>
          <p className="mt-2 text-sm text-zinc-600">
            {formatAuthors(data.authors)}
          </p>

          {data.categories.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-1.5">
              {data.categories.map((category) => (
                <Link
                  key={category}
                  href={`/search?q=${encodeURIComponent(category)}`}
                  className="rounded-full bg-zinc-100 px-2.5 py-1 text-xs font-medium text-zinc-700 transition-colors hover:bg-zinc-200"
                >
                  {category}
                </Link>
              ))}
            </div>
          )}

          <dl className="mt-6 grid grid-cols-1 gap-x-6 gap-y-3 text-sm sm:grid-cols-2">
            <div>
              <dt className="text-xs font-medium uppercase tracking-wide text-zinc-400">
                Published
              </dt>
              <dd className="mt-0.5 text-zinc-800">
                {formatYear(data.publicationYear)}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium uppercase tracking-wide text-zinc-400">
                Publisher
              </dt>
              <dd className="mt-0.5 text-zinc-800">
                {data.publisher ?? "Unknown"}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium uppercase tracking-wide text-zinc-400">
                Language
              </dt>
              <dd className="mt-0.5 text-zinc-800">
                {data.language ?? "Unknown"}
              </dd>
            </div>
            <div>
              <dt className="text-xs font-medium uppercase tracking-wide text-zinc-400">
                ISBN
              </dt>
              <dd className="mt-0.5 text-zinc-800">{data.isbn ?? "—"}</dd>
            </div>
          </dl>

          <div className="mt-8">
            <h2 className="text-sm font-semibold text-zinc-900">Description</h2>
            <p className="mt-2 whitespace-pre-line text-sm leading-relaxed text-zinc-700">
              {data.description ?? "No description available for this book."}
            </p>
          </div>

          {data.externalUrl && (
            <a
              href={data.externalUrl}
              target="_blank"
              rel="noreferrer"
              className="mt-6 inline-flex items-center gap-2 rounded-lg bg-zinc-900 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-zinc-700"
            >
              View on Open Library ↗
            </a>
          )}
        </div>
      </div>
    </div>
  );
}
