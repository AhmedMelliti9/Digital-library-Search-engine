import type { Algorithm } from "@/types/book";

export interface Preferences {
  defaultAlgorithm: Algorithm;
  pageSize: number;
}

export const PAGE_SIZE_OPTIONS = [10, 20, 50, 100] as const;

export const DEFAULT_PREFERENCES: Preferences = {
  defaultAlgorithm: "bm25",
  pageSize: 20,
};

export function sanitizePreferences(input: unknown): Preferences {
  const value =
    input && typeof input === "object"
      ? (input as Partial<Preferences>)
      : {};

  const defaultAlgorithm: Algorithm =
    value.defaultAlgorithm === "tfidf" ? "tfidf" : "bm25";

  const pageSize = (PAGE_SIZE_OPTIONS as readonly number[]).includes(
    value.pageSize ?? -1,
  )
    ? (value.pageSize as number)
    : DEFAULT_PREFERENCES.pageSize;

  return { defaultAlgorithm, pageSize };
}
