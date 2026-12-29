"use client";

import { useRouter } from "next/navigation";
import { type FormEvent, useState } from "react";
import { useSearchHistory } from "@/hooks/useSearchHistory";

interface SearchBarProps {
  initialQuery?: string;
  placeholder?: string;
  autoFocus?: boolean;
  size?: "md" | "lg";
}

export default function SearchBar({
  initialQuery = "",
  placeholder = "Search for books, authors, or subjects...",
  autoFocus = false,
  size = "md",
}: SearchBarProps) {
  const router = useRouter();
  const { add } = useSearchHistory();
  const [value, setValue] = useState(initialQuery);

  const large = size === "lg";

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const query = value.trim();
    if (!query) return;
    add(query);
    router.push(`/search?q=${encodeURIComponent(query)}`);
  }

  return (
    <form
      onSubmit={handleSubmit}
      className={`flex w-full items-center gap-2 rounded-xl border border-zinc-300 bg-white p-1.5 shadow-sm transition-colors focus-within:border-zinc-900 ${
        large ? "sm:p-2" : ""
      }`}
    >
      <input
        type="text"
        value={value}
        onChange={(event) => setValue(event.target.value)}
        placeholder={placeholder}
        autoFocus={autoFocus}
        className={`min-w-0 flex-1 bg-transparent px-3 text-zinc-900 outline-none placeholder:text-zinc-400 ${
          large ? "py-3 text-base" : "py-2 text-sm"
        }`}
        aria-label="Search query"
      />
      <button
        type="submit"
        className={`shrink-0 rounded-lg bg-zinc-900 font-medium text-white transition-colors hover:bg-zinc-700 ${
          large ? "px-6 py-3 text-sm" : "px-4 py-2 text-sm"
        }`}
      >
        Search
      </button>
    </form>
  );
}
