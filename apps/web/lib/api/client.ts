/** The only place that talks to the API. */
import { API_BASE_URL } from "@/config/env";

import type { Endpoint } from "./endpoints";
import type { Health, ScenarioActivated } from "./types";

const TIMEOUT_MS = 10_000;

interface ErrorEnvelope {
  error?: { code?: string; message?: string; request_id?: string | null };
}

interface ApiErrorDetails {
  status?: number;
  code?: string;
  requestId?: string;
}

/** `network`: no answer was received. `http`: the API answered with an error. */
export class ApiError extends Error {
  readonly status?: number;
  readonly code?: string;
  readonly requestId?: string;

  constructor(
    readonly kind: "network" | "http",
    message: string,
    details: ApiErrorDetails = {},
  ) {
    super(message);
    this.name = "ApiError";
    this.status = details.status;
    this.code = details.code;
    this.requestId = details.requestId;
  }

  /** No answer, or an API without its database. */
  get suggestsOutage(): boolean {
    return this.kind === "network" || this.status === 503;
  }

  /** The ID does not exist or is malformed. Asking again cannot help. */
  get isWrongId(): boolean {
    return this.status === 404 || this.status === 422;
  }
}

const outageListeners = new Set<() => void>();

/** Calls `listener` whenever a request fails as it would in an outage. Returns the way to stop. */
export function onSuspectedOutage(listener: () => void): () => void {
  outageListeners.add(listener);
  return () => void outageListeners.delete(listener);
}

async function send(url: string, init: RequestInit = {}): Promise<Response> {
  const timeout = AbortSignal.timeout(TIMEOUT_MS);
  const signal = init.signal ? AbortSignal.any([init.signal, timeout]) : timeout;
  try {
    return await fetch(API_BASE_URL + url, {
      ...init,
      signal,
      cache: "no-store",
      headers: { Accept: "application/json" },
    });
  } catch {
    throw new ApiError("network", "The API cannot be reached.");
  }
}

function envelopeError(status: number, body: unknown): ApiError {
  const error = (body as ErrorEnvelope | null)?.error;
  return new ApiError("http", error?.message ?? `The API answered with status ${status}.`, {
    status,
    code: error?.code,
    requestId: error?.request_id ?? undefined,
  });
}

async function readBody<Content>(response: Response): Promise<Content> {
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) throw envelopeError(response.status, body);
  if (body === null) {
    throw new ApiError("http", "The API sent an answer that could not be read.", {
      status: response.status,
    });
  }
  return body as Content;
}

async function request<Content>(url: string, init: RequestInit): Promise<Content> {
  try {
    return await readBody<Content>(await send(url, init));
  } catch (reason) {
    const isCancelled = init.signal?.aborted;
    if (!isCancelled && reason instanceof ApiError && reason.suggestsOutage) {
      outageListeners.forEach((listener) => listener());
    }
    throw reason;
  }
}

export function fetchJson<Content>(
  endpoint: Endpoint<Content>,
  signal?: AbortSignal,
): Promise<Content> {
  return request(endpoint.url, { signal });
}

/** A 503 health report is still an answer: the API runs, but its database does not. */
export async function fetchHealth(): Promise<Health> {
  const response = await send("/api/v1/system/health");
  const body = (await response.json().catch(() => null)) as Health | null;
  if (!body?.database) throw envelopeError(response.status, body);
  return body;
}

export function activateScenario(key: string): Promise<ScenarioActivated> {
  return request(`/api/v1/demo/scenarios/${encodeURIComponent(key)}/activate`, { method: "POST" });
}

export function toApiError(reason: unknown): ApiError {
  return reason instanceof ApiError
    ? reason
    : new ApiError("http", "The dashboard could not process the answer of the API.");
}
