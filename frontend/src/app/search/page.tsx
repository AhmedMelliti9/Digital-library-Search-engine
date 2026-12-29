import { Suspense } from "react";
import SearchView from "@/components/SearchView";

export default function SearchPage() {
  return (
    <Suspense
      fallback={
        <div className="mx-auto w-full max-w-6xl px-4 py-10 text-sm text-zinc-500 sm:px-6">
          Loading search…
        </div>
      }
    >
      <SearchView />
    </Suspense>
  );
}
