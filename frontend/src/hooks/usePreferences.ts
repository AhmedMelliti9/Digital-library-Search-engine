"use client";

import { useCallback, useMemo, useSyncExternalStore } from "react";
import { useHydrated } from "@/hooks/useHydrated";
import {
  DEFAULT_PREFERENCES,
  type Preferences,
  sanitizePreferences,
} from "@/types/preferences";
import {
  PREFERENCES_EVENT,
  PREFERENCES_KEY,
  createJsonStore,
  readJSON,
  writeJSON,
} from "@/utils/storage";

const preferencesStore = createJsonStore<Preferences>(
  PREFERENCES_KEY,
  PREFERENCES_EVENT,
  DEFAULT_PREFERENCES,
);

export function usePreferences() {
  const raw = useSyncExternalStore(
    preferencesStore.subscribe,
    preferencesStore.getSnapshot,
    preferencesStore.getServerSnapshot,
  );
  const hydrated = useHydrated();

  const preferences = useMemo(
    () => sanitizePreferences(raw),
    [raw],
  );

  const update = useCallback((patch: Partial<Preferences>) => {
    const current = sanitizePreferences(
      readJSON<Preferences>(PREFERENCES_KEY, DEFAULT_PREFERENCES),
    );
    const next = sanitizePreferences({ ...current, ...patch });
    writeJSON(PREFERENCES_KEY, next);
    window.dispatchEvent(new Event(PREFERENCES_EVENT));
  }, []);

  const reset = useCallback(() => {
    writeJSON(PREFERENCES_KEY, DEFAULT_PREFERENCES);
    window.dispatchEvent(new Event(PREFERENCES_EVENT));
  }, []);

  return { preferences, update, reset, hydrated };
}
