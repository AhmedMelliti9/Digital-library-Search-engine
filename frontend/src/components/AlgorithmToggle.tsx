"use client";

import type { Algorithm } from "@/types/book";

interface AlgorithmToggleProps {
  value: Algorithm;
  onChange: (value: Algorithm) => void;
}

const options: { value: Algorithm; label: string; hint: string }[] = [
  { value: "bm25", label: "BM25", hint: "Best general relevance" },
  { value: "tfidf", label: "TF-IDF", hint: "Classic vector space" },
];

export default function AlgorithmToggle({
  value,
  onChange,
}: AlgorithmToggleProps) {
  return (
    <div
      role="group"
      aria-label="Ranking algorithm"
      className="inline-flex rounded-lg border border-zinc-300 bg-zinc-100 p-0.5"
    >
      {options.map((option) => {
        const active = option.value === value;
        return (
          <button
            key={option.value}
            type="button"
            onClick={() => onChange(option.value)}
            title={option.hint}
            aria-pressed={active}
            className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
              active
                ? "bg-white text-zinc-900 shadow-sm"
                : "text-zinc-500 hover:text-zinc-800"
            }`}
          >
            {option.label}
          </button>
        );
      })}
    </div>
  );
}
