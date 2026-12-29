export type Algorithm = "tfidf" | "bm25";

export type SortOption = "relevance" | "newest" | "oldest" | "alphabetical";

export interface Book {
  id: string;
  title: string;
  authors: string[];
  publicationYear: number | null;
  description: string | null;
  categories: string[];
  isbn: string | null;
  publisher: string | null;
  language: string | null;
  coverUrl: string | null;
  externalUrl: string | null;
}

export interface SearchResultItem extends Book {
  relevanceScore: number;
}

export interface SearchResponse {
  query: string;
  algorithm: string;
  sort: string;
  total_results: number;
  page: number;
  limit: number;
  results: SearchResultItem[];
}

export interface BookListResponse {
  total: number;
  page: number;
  limit: number;
  results: Book[];
}

export interface CategoryItem {
  category: string;
  count: number;
}

export interface FilterOptions {
  categories: CategoryItem[];
  languages: string[];
  publishers: string[];
  year_min: number | null;
  year_max: number | null;
}

export interface SearchQuery {
  q: string;
  algorithm?: Algorithm;
  page?: number;
  limit?: number;
  author?: string;
  category?: string;
  language?: string;
  year_from?: number | string;
  year_to?: number | string;
  sort?: SortOption;
}
