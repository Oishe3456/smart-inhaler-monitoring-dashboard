/**
 * Read endpoints, typed from the generated contract. A route, parameter or answer that changes in
 * the API breaks the type check here instead of the page.
 */
import type { paths } from "@/types/api";

type GetOperation<Route extends keyof paths> = Exclude<paths[Route]["get"], undefined>;

type Parameters<Route extends keyof paths> =
  GetOperation<Route> extends { parameters: infer Declared }
    ? Pick<Declared, Extract<keyof Declared, "path" | "query">>
    : never;

type Body<Route extends keyof paths> =
  GetOperation<Route> extends {
    responses: { 200: { content: { "application/json": infer Content } } };
  }
    ? Content
    : never;

export interface Endpoint<Content> {
  readonly url: string;
  /** Type information only. Never present at run time. */
  readonly content?: Content;
}

/** Largest page the API allows. */
const MAX_PAGE_SIZE = 200;

function get<Route extends keyof paths>(
  route: Route,
  parameters: Parameters<Route>,
): Endpoint<Body<Route>> {
  const { path = {}, query = {} } = parameters as {
    path?: Record<string, string>;
    query?: Record<string, string | number | null | undefined>;
  };
  const pathname = Object.entries(path).reduce(
    (url, [name, value]) => url.replace(`{${name}}`, encodeURIComponent(value)),
    route as string,
  );
  const search = new URLSearchParams();
  for (const [name, value] of Object.entries(query)) {
    if (value !== undefined && value !== null) search.set(name, String(value));
  }
  return { url: search.size > 0 ? `${pathname}?${search}` : pathname };
}

export const endpoints = {
  patients: () => get("/api/v1/patients", { query: { page_size: MAX_PAGE_SIZE } }),
  newestSession: (patientId: string | null) =>
    get("/api/v1/sessions", { query: { patient_id: patientId, page_size: 1 } }),
  sessionsOf: (patientId: string) =>
    get("/api/v1/sessions", { query: { patient_id: patientId, page_size: MAX_PAGE_SIZE } }),
  session: (sessionId: string) =>
    get("/api/v1/sessions/{session_id}", { path: { session_id: sessionId } }),
  overview: (sessionId: string) =>
    get("/api/v1/dashboard/overview", { query: { session_id: sessionId } }),
  devices: () => get("/api/v1/devices/status", {}),
  scenarios: () => get("/api/v1/demo/scenarios", {}),
};
