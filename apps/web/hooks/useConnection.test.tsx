import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";

import { fetchJson } from "@/lib/api/client";
import { endpoints } from "@/lib/api/endpoints";
import { FakeApi } from "@/test/api";
import { degraded, healthy } from "@/test/fixtures";

import { useConnection } from "./useConnection";

beforeEach(() => void vi.useFakeTimers());
afterEach(() => void vi.useRealTimers());

const settle = (ms = 0) => act(() => vi.advanceTimersByTimeAsync(ms));

it("is connecting until the first answer, then online", async () => {
  new FakeApi().on("/system/health", healthy);
  const { result } = renderHook(() => useConnection());
  expect(result.current.state).toBe("CONNECTING");
  await settle();
  expect(result.current).toMatchObject({ state: "ONLINE", isDatabaseAvailable: true, recoveries: 0 });
});

it("notices an outage and the recovery without any action by the user", async () => {
  const api = new FakeApi().on("/system/health", healthy);
  const { result } = renderHook(() => useConnection());
  await settle();

  api.isDown = true;
  await settle(20_000);
  expect(result.current).toMatchObject({ state: "OFFLINE", recoveries: 0 });

  api.isDown = false;
  await settle(20_000);
  expect(result.current).toMatchObject({ state: "ONLINE", recoveries: 1 });
});

it("checks at once when requests fail, and only once when they fail together", async () => {
  const api = new FakeApi().on("/system/health", healthy);
  const { result } = renderHook(() => useConnection());
  await settle();

  api.isDown = true;
  const requests = [endpoints.patients(), endpoints.devices(), endpoints.scenarios()];
  await act(() => Promise.allSettled(requests.map((endpoint) => fetchJson<unknown>(endpoint))));
  await settle();
  expect(result.current.state).toBe("OFFLINE");
  expect(api.requests.filter((request) => request === "GET /system/health")).toHaveLength(2);
});

it("stays offline while it keeps trying, instead of flickering", async () => {
  const api = new FakeApi();
  api.isDown = true;
  const states = new Set<string>();
  const { result } = renderHook(() => {
    const connection = useConnection();
    states.add(connection.state);
    return connection;
  });
  await settle(60_000);
  expect(result.current.state).toBe("OFFLINE");
  expect([...states]).toEqual(["CONNECTING", "OFFLINE"]);
  expect(api.requests.length).toBeGreaterThan(3);
});

it("counts the return of the database as a recovery, so that data is loaded again", async () => {
  const api = new FakeApi().on("/system/health", degraded, 503);
  const { result } = renderHook(() => useConnection());
  await settle();
  expect(result.current).toMatchObject({ state: "ONLINE", isDatabaseAvailable: false });

  api.on("/system/health", healthy);
  await settle(20_000);
  expect(result.current).toMatchObject({ isDatabaseAvailable: true, recoveries: 1 });
});

it("stops asking after the page is closed", async () => {
  const api = new FakeApi().on("/system/health", healthy);
  const { unmount } = renderHook(() => useConnection());
  await settle();
  unmount();
  await settle(60_000);
  expect(api.requests).toHaveLength(1);
});
