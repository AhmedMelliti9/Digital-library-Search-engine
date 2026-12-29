"use client";

import { type FormEvent } from "react";
import type { FilterOptions } from "@/types/book";

export interface FilterValues {
  author: string;
  category: string;
  language: string;
  yearFrom: string;
  yearTo: string;
}

interface FilterPanelProps {
  options: FilterOptions | null;
  values: FilterValues;
  onApply: (values: FilterValues) => void;
  onClear: () => void;
}

export default function FilterPanel({
  options,
  values,
  onApply,
  onClear,
}: FilterPanelProps) {
  const signature = [
    values.author,
    values.category,
    values.language,
    values.yearFrom,
    values.yearTo,
  ].join("\u0000");

  const activeCount = Object.values(values).filter(Boolean).length;

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    onApply({
      author: String(formData.get("author") ?? "").trim(),
      category: String(formData.get("category") ?? ""),
      language: String(formData.get("language") ?? ""),
      yearFrom: String(formData.get("yearFrom") ?? ""),
      yearTo: String(formData.get("yearTo") ?? ""),
    });
  }

  return (
    <form
      key={signature}
      onSubmit={handleSubmit}
      className="rounded-xl border border-zinc-200 bg-white p-4 shadow-sm"
    >
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-zinc-900">Filters</h2>
        {activeCount > 0 && (
          <span className="rounded-full bg-zinc-900 px-2 py-0.5 text-[11px] font-medium text-white">
            {activeCount} active
          </span>
        )}
      </div>

      <div className="mt-4 space-y-4">
        <label className="block">
          <span className="text-xs font-medium text-zinc-600">Category</span>
          <select
            name="category"
            defaultValue={values.category}
            className="mt-1 w-full rounded-lg border border-zinc-300 bg-white px-2.5 py-2 text-sm text-zinc-900 outline-none focus:border-zinc-900"
          >
            <option value="">All categories</option>
            {options?.categories.map((item) => (
              <option key={item.category} value={item.category}>
                {item.category} ({item.count})
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="text-xs font-medium text-zinc-600">Language</span>
          <select
            name="language"
            defaultValue={values.language}
            className="mt-1 w-full rounded-lg border border-zinc-300 bg-white px-2.5 py-2 text-sm text-zinc-900 outline-none focus:border-zinc-900"
          >
            <option value="">All languages</option>
            {options?.languages.map((language) => (
              <option key={language} value={language}>
                {language}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="text-xs font-medium text-zinc-600">Author</span>
          <input
            type="text"
            name="author"
            defaultValue={values.author}
            placeholder="e.g. Orwell"
            className="mt-1 w-full rounded-lg border border-zinc-300 px-2.5 py-2 text-sm text-zinc-900 outline-none placeholder:text-zinc-400 focus:border-zinc-900"
          />
        </label>

        <div>
          <span className="text-xs font-medium text-zinc-600">
            Publication year
          </span>
          <div className="mt-1 flex items-center gap-2">
            <input
              type="number"
              name="yearFrom"
              defaultValue={values.yearFrom}
              placeholder={options?.year_min ? String(options.year_min) : "From"}
              min={options?.year_min ?? undefined}
              max={options?.year_max ?? undefined}
              className="w-full rounded-lg border border-zinc-300 px-2.5 py-2 text-sm text-zinc-900 outline-none placeholder:text-zinc-400 focus:border-zinc-900"
            />
            <span className="text-zinc-400">–</span>
            <input
              type="number"
              name="yearTo"
              defaultValue={values.yearTo}
              placeholder={options?.year_max ? String(options.year_max) : "To"}
              min={options?.year_min ?? undefined}
              max={options?.year_max ?? undefined}
              className="w-full rounded-lg border border-zinc-300 px-2.5 py-2 text-sm text-zinc-900 outline-none placeholder:text-zinc-400 focus:border-zinc-900"
            />
          </div>
        </div>
      </div>

      <div className="mt-5 flex gap-2">
        <button
          type="submit"
          className="flex-1 rounded-lg bg-zinc-900 px-3 py-2 text-sm font-medium text-white transition-colors hover:bg-zinc-700"
        >
          Apply
        </button>
        <button
          type="button"
          onClick={onClear}
          className="rounded-lg border border-zinc-300 px-3 py-2 text-sm font-medium text-zinc-700 transition-colors hover:bg-zinc-100"
        >
          Clear
        </button>
      </div>
    </form>
  );
}
