"use client";

import { type DependencyList, useEffect, useState } from "react";

interface AsyncState<T> {
  key: string;
  data: T | null;
  error: string | null;
}

interface AsyncResult<T> {
  data: T | null;
  error: string | null;
  loading: boolean;
}

export function useAsync<T>(
  factory: (signal: AbortSignal) => Promise<T>,
  deps: DependencyList,
): AsyncResult<T> {
  const signature = JSON.stringify(deps);
  const [state, setState] = useState<AsyncState<T>>({
    key: "",
    data: null,
    error: null,
  });

  useEffect(() => {
    const controller = new AbortController();
    let active = true;

    factory(controller.signal)
      .then((data) => {
        if (active) setState({ key: signature, data, error: null });
      })
      .catch((error: unknown) => {
        if (!active) return;
        if (error instanceof DOMException && error.name === "AbortError") {
          return;
        }
        const message =
          error instanceof Error ? error.message : "Something went wrong.";
        setState({ key: signature, data: null, error: message });
      });

    return () => {
      active = false;
      controller.abort();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [signature]);

  const loading = state.key !== signature;

  return {
    data: loading ? null : state.data,
    error: loading ? null : state.error,
    loading,
  };
}
