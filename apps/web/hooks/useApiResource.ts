"use client";

import { useEffect, useState } from "react";

import { type ApiError, fetchJson, toApiError } from "@/lib/api/client";
import type { Endpoint } from "@/lib/api/endpoints";

export interface Resource<Content> {
  data: Content | undefined;
  error: ApiError | null;
  /** The first answer for this endpoint has not arrived. */
  isLoading: boolean;
  /** An answer is shown and a newer one was requested. */
  isRefreshing: boolean;
}

interface Settled<Content> {
  url: string;
  revision: number;
  data: Content | undefined;
  error: ApiError | null;
}

/**
 * Load an endpoint, and load it again whenever `revision` changes.
 *
 * Data always belongs to the current endpoint. When it changes, the old answer is dropped and an
 * answer still on its way is cancelled, so an endpoint that is opened again is asked again. When a
 * refresh fails, the last data stays available next to the error.
 */
export function useApiResource<Content>(
  endpoint: Endpoint<Content> | null,
  revision = 0,
): Resource<Content> {
  const url = endpoint?.url ?? null;
  const [settled, setSettled] = useState<Settled<Content> | null>(null);
  if (settled !== null && settled.url !== url) setSettled(null);

  useEffect(() => {
    if (url === null) return;
    const controller = new AbortController();
    const isObsolete = () => controller.signal.aborted;

    fetchJson<Content>({ url }, controller.signal).then(
      (data) => {
        if (!isObsolete()) setSettled({ url, revision, data, error: null });
      },
      (reason: unknown) => {
        if (isObsolete()) return;
        setSettled((previous) => ({
          url,
          revision,
          data: previous?.data,
          error: toApiError(reason),
        }));
      },
    );
    return () => controller.abort();
  }, [url, revision]);

  return {
    data: settled?.data,
    error: settled?.error ?? null,
    isLoading: url !== null && settled === null,
    isRefreshing: settled !== null && settled.revision !== revision,
  };
}

/** Two resources that are only useful together. */
export function combineResources<First, Second>(
  first: Resource<First>,
  second: Resource<Second>,
): Resource<[First, Second]> {
  const isComplete = first.data !== undefined && second.data !== undefined;
  return {
    data: isComplete ? [first.data as First, second.data as Second] : undefined,
    error: first.error ?? second.error,
    isLoading: first.isLoading || second.isLoading,
    isRefreshing: first.isRefreshing || second.isRefreshing,
  };
}
