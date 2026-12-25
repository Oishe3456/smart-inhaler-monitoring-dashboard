import { describe, expect, it, vi } from "vitest";

import { FakeApi, page } from "@/test/api";
import { degraded } from "@/test/fixtures";

import {
  activateScenario,
  ApiError,
  fetchHealth,
  fetchJson,
  onSuspectedOutage,
} from "./client";
import { endpoints } from "./endpoints";

async function failure(promise: Promise<unknown>): Promise<ApiError> {
  const error = await promise.then(
    () => null,
    (reason: unknown) => reason,
  );
  if (!(error instanceof ApiError)) throw new Error("expected an ApiError");
  return error;
}

it("returns the body of a successful answer", async () => {
  new FakeApi().on("/patients?page_size=200", page([]));
  await expect(fetchJson(endpoints.patients())).resolves.toEqual(page([]));
});

it("carries code, message and request ID of the error envelope", async () => {
  new FakeApi().on(
    "/sessions/SES-999",
    { error: { code: "SESSION_NOT_FOUND", message: "Session SES-999 does not exist.", request_id: "req-1" } },
    404,
  );
  const error = await failure(fetchJson(endpoints.session("SES-999")));
  expect(error).toMatchObject({
    kind: "http",
    status: 404,
    code: "SESSION_NOT_FOUND",
    message: "Session SES-999 does not exist.",
    requestId: "req-1",
  });
});

it("still explains an error that has no envelope", async () => {
  new FakeApi().on("/patients?page_size=200", "Bad gateway", 502);
  const error = await failure(fetchJson(endpoints.patients()));
  expect(error).toMatchObject({ kind: "http", status: 502 });
  expect(error.message).toMatch(/502/);
});

it("tells an unreachable API apart from an API that answers with an error", async () => {
  new FakeApi().isDown = true;
  expect((await failure(fetchJson(endpoints.patients()))).kind).toBe("network");
});

it("treats a degraded health report as an answer, not as an outage", async () => {
  new FakeApi().on("/system/health", degraded, 503);
  await expect(fetchHealth()).resolves.toEqual(degraded);
});

describe("a suspected outage", () => {
  async function reportsOf(request: () => Promise<unknown>): Promise<number> {
    const listener = vi.fn();
    const stop = onSuspectedOutage(listener);
    await failure(request());
    stop();
    return listener.mock.calls.length;
  }

  it("is reported when the API does not answer or has no database", async () => {
    const api = new FakeApi().on("/patients?page_size=200", {}, 503);
    expect(await reportsOf(() => fetchJson(endpoints.patients()))).toBe(1);
    api.isDown = true;
    expect(await reportsOf(() => fetchJson(endpoints.devices()))).toBe(1);
    expect(await reportsOf(() => activateScenario("normal"))).toBe(1);
  });

  it("is not reported for other errors", async () => {
    new FakeApi().on("/patients?page_size=200", {}, 500);
    expect(await reportsOf(() => fetchJson(endpoints.patients()))).toBe(0);
    expect(await reportsOf(() => fetchJson(endpoints.session("SES-999")))).toBe(0);
  });

  it("is not reported for a request that was cancelled on purpose", async () => {
    new FakeApi().isDown = true;
    expect(await reportsOf(() => fetchJson(endpoints.devices(), AbortSignal.abort()))).toBe(0);
  });
});

it("escapes values that go into the address", () => {
  expect(endpoints.session("a/b?c").url).toBe("/api/v1/sessions/a%2Fb%3Fc");
});

it("activates a scenario with POST", async () => {
  const api = new FakeApi().on(
    "POST /demo/scenarios/normal/activate",
    { session_id: "SES-009", patient_id: "PAT-001" },
    201,
  );
  await expect(activateScenario("normal")).resolves.toEqual({
    session_id: "SES-009",
    patient_id: "PAT-001",
  });
  expect(api.requests).toEqual(["POST /demo/scenarios/normal/activate"]);
});
