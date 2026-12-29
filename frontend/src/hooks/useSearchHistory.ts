"use client";

import { useCallback, useSyncExternalStore } from "react";
import { useHydrated } from "@/hooks/useHydrated";
import {
  HISTORY_EVENT,
  HISTORY_KEY,
  createJsonStore,
  readJSON,
  writeJSON,
} from "@/utils/storage";

const MAX_HISTORY = 20;
const EMPTY: string[] = [];

const historyStore = createJsonStore<string[]>(
  HISTORY_KEY,
  HISTORY_EVENT,
  EMPTY,
);

export function useSearchHistory() {
  const history = useSyncExternalStore(
    historyStore.subscribe,
    historyStore.getSnapshot,
    historyStore.getServerSnapshot,
  );
  const hydrated = useHydrated();

  const add = useCallback((query: string) => {
    const trimmed = query.trim();
    if (!trimmed) return;
    const current = readJSON<string[]>(HISTORY_KEY, []);
    const deduped = current.filter(
      (item) => item.toLowerCase() !== trimmed.toLowerCase(),
    );
    const next = [trimmed, ...deduped].slice(0, MAX_HISTORY);
    writeJSON(HISTORY_KEY, next);
    window.dispatchEvent(new Event(HISTORY_EVENT));
  }, []);

  const clear = useCallback(() => {
    writeJSON(HISTORY_KEY, []);
    window.dispatchEvent(new Event(HISTORY_EVENT));
  }, []);

  return { history, add, clear, hydrated };
}
