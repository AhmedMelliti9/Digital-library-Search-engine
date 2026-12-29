"use client";

import { useCallback, useSyncExternalStore } from "react";
import { useHydrated } from "@/hooks/useHydrated";
import {
  FAVORITES_EVENT,
  FAVORITES_KEY,
  createJsonStore,
  readJSON,
  writeJSON,
} from "@/utils/storage";

const EMPTY: string[] = [];

const favoritesStore = createJsonStore<string[]>(
  FAVORITES_KEY,
  FAVORITES_EVENT,
  EMPTY,
);

export function useFavorites() {
  const favorites = useSyncExternalStore(
    favoritesStore.subscribe,
    favoritesStore.getSnapshot,
    favoritesStore.getServerSnapshot,
  );
  const hydrated = useHydrated();

  const toggle = useCallback((id: string) => {
    const current = readJSON<string[]>(FAVORITES_KEY, []);
    const next = current.includes(id)
      ? current.filter((item) => item !== id)
      : [...current, id];
    writeJSON(FAVORITES_KEY, next);
    window.dispatchEvent(new Event(FAVORITES_EVENT));
  }, []);

  const isFavorite = useCallback(
    (id: string) => favorites.includes(id),
    [favorites],
  );

  return {
    favorites,
    isFavorite,
    toggle,
    hydrated,
    count: favorites.length,
  };
}
