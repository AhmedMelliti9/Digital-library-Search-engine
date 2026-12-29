export const FAVORITES_KEY = "dl.favorites";
export const HISTORY_KEY = "dl.searchHistory";
export const PREFERENCES_KEY = "dl.preferences";

export const FAVORITES_EVENT = "dl:favorites-changed";
export const HISTORY_EVENT = "dl:history-changed";
export const PREFERENCES_EVENT = "dl:preferences-changed";

export function isBrowser(): boolean {
  return typeof window !== "undefined";
}

export function readJSON<T>(key: string, fallback: T): T {
  if (!isBrowser()) return fallback;
  try {
    const raw = window.localStorage.getItem(key);
    if (!raw) return fallback;
    return JSON.parse(raw) as T;
  } catch {
    return fallback;
  }
}

export function writeJSON<T>(key: string, value: T): void {
  if (!isBrowser()) return;
  try {
    window.localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // storage may be unavailable (private mode / quota)
  }
}

export interface JsonStore<T> {
  getSnapshot: () => T;
  getServerSnapshot: () => T;
  subscribe: (listener: () => void) => () => void;
}

export function createJsonStore<T>(
  key: string,
  eventName: string,
  fallback: T,
): JsonStore<T> {
  let cache: T = fallback;
  let cacheRaw: string | null = null;

  const getSnapshot = (): T => {
    if (!isBrowser()) return fallback;
    let raw: string | null = null;
    try {
      raw = window.localStorage.getItem(key);
    } catch {
      return fallback;
    }
    if (raw !== cacheRaw) {
      cacheRaw = raw;
      if (raw === null) {
        cache = fallback;
      } else {
        try {
          cache = JSON.parse(raw) as T;
        } catch {
          cache = fallback;
        }
      }
    }
    return cache;
  };

  const getServerSnapshot = (): T => fallback;

  const subscribe = (listener: () => void): (() => void) => {
    if (!isBrowser()) return () => {};
    const handle = () => {
      cacheRaw = null;
      listener();
    };
    window.addEventListener("storage", handle);
    window.addEventListener(eventName, handle);
    return () => {
      window.removeEventListener("storage", handle);
      window.removeEventListener(eventName, handle);
    };
  };

  return { getSnapshot, getServerSnapshot, subscribe };
}
