import { Suspense } from "react";
import BookDetails from "@/components/BookDetails";

function BookSkeleton() {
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

async function BookContent({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <BookDetails id={id} />;
}

export default function BookPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  return (
    <Suspense fallback={<BookSkeleton />}>
      <BookContent params={params} />
    </Suspense>
  );
}
