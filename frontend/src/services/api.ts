import type {
  Book,
  BookListResponse,
  CategoryItem,
  FilterOptions,
  SearchQuery,
  SearchResponse,
} from "@/types/book";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

type ParamValue = string | number | undefined | null;

async function apiGet<T>(
  path: string,
  params?: Record<string, ParamValue>,
  signal?: AbortSignal,
): Promise<T> {
  const query = new URLSearchParams();
  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== "") {
        query.set(key, String(value));
      }
    }
  }
  const suffix = query.toString() ? `?${query.toString()}` : "";
  const response = await fetch(`${API_BASE}${path}${suffix}`, {
    signal,
    cache: "no-store",
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      if (body?.detail) detail = String(body.detail);
    } catch {
      // ignore non-JSON error bodies
    }
    throw new Error(detail);
  }

  return (await response.json()) as T;
}

export function searchBooks(
  search: SearchQuery,
  signal?: AbortSignal,
): Promise<SearchResponse> {
  return apiGet<SearchResponse>(
    "/api/search",
    {
      q: search.q,
      algorithm: search.algorithm,
      page: search.page,
      limit: search.limit,
      author: search.author,
      category: search.category,
      language: search.language,
      year_from: search.year_from,
      year_to: search.year_to,
      sort: search.sort,
    },
    signal,
  );
}

export function getBooks(
  page = 1,
  limit = 20,
  signal?: AbortSignal,
): Promise<BookListResponse> {
  return apiGet<BookListResponse>("/api/books", { page, limit }, signal);
}

export function getBook(id: string, signal?: AbortSignal): Promise<Book> {
  return apiGet<Book>(`/api/books/${encodeURIComponent(id)}`, undefined, signal);
}

export function getCategories(signal?: AbortSignal): Promise<CategoryItem[]> {
  return apiGet<CategoryItem[]>("/api/categories", undefined, signal);
}

export function getFilters(signal?: AbortSignal): Promise<FilterOptions> {
  return apiGet<FilterOptions>("/api/filters", undefined, signal);
}
