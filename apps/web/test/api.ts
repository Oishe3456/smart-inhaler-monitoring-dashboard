/** Stand-in for the backend. It replaces `fetch`, so the real client code is exercised. */
import { vi } from "vitest";

import type { SessionSummary } from "@/lib/api/types";

import * as fixtures from "./fixtures";

interface Answer {
  status: number;
  body: unknown;
}

const NOT_FOUND = (message: string): Answer => ({
  status: 404,
  body: { error: { code: "NOT_FOUND", message, details: [], request_id: "req-test" } },
});

export const page = (items: unknown[]) => ({ items, page: 1, page_size: 200, total: items.length });

export class FakeApi {
  /** Requests in order, for example `GET /sessions?page_size=1`. */
  readonly requests: string[] = [];
  isDown = false;

  private readonly answers = new Map<string, Answer>();
  private readonly gates = new Map<string, Promise<void>>();

  constructor() {
    vi.stubGlobal("fetch", (input: string, init?: RequestInit) => this.answer(input, init));
  }

  /** `request` is a path below /api/v1, optionally with a method: `POST /demo/...`. */
  on(request: string, body: unknown, status = 200): this {
    this.answers.set(request.includes(" ") ? request : `GET ${request}`, { status, body });
    return this;
  }

  /** Keep answers for this path waiting until the returned function is called. */
  hold(path: string, method = "GET"): () => void {
    let release = () => {};
    this.gates.set(`${method} ${path}`, new Promise((resolve) => (release = resolve)));
    return () => release();
  }

  private async answer(input: string, init?: RequestInit): Promise<Response> {
    const request = `${init?.method ?? "GET"} ${input.replace("http://api.test/api/v1", "")}`;
    this.requests.push(request);
    await this.gates.get(request);
    if (this.isDown) throw new TypeError("Failed to fetch");
    const { status, body } = this.answers.get(request) ?? NOT_FOUND(`${request} is not defined.`);
    return new Response(JSON.stringify(body), { status });
  }
}

/** Two patients and three sessions, all simulated. */
export function createDemoApi(sessions: SessionSummary[] = fixtures.sessions): FakeApi {
  const api = new FakeApi();
  api.on("/system/health", fixtures.healthy);
  api.on("/patients?page_size=200", page(sessions.length ? fixtures.patients : []));
  api.on("/sessions?page_size=1", page(sessions.slice(0, 1)));
  api.on("/devices/status", { items: [fixtures.onlineDevice] });
  api.on("/demo/scenarios", fixtures.scenarios);
  for (const { patient_id } of fixtures.patients) {
    const own = sessions.filter((session) => session.patient_id === patient_id);
    api.on(`/sessions?patient_id=${patient_id}&page_size=1`, page(own.slice(0, 1)));
    api.on(`/sessions?patient_id=${patient_id}&page_size=200`, page(own));
  }
  for (const session of sessions) {
    api.on(`/sessions/${session.session_id}`, fixtures.sessionDetail(session));
    api.on(`/dashboard/overview?session_id=${session.session_id}`, fixtures.overview(session));
  }
  return api;
}
