import { act, renderHook, waitFor } from "@testing-library/react";
import { expect, it } from "vitest";

import { endpoints } from "@/lib/api/endpoints";
import { FakeApi } from "@/test/api";
import { sessionDetail, sessions } from "@/test/fixtures";

import { useApiResource } from "./useApiResource";

const [first, , second] = sessions;

function open(id: string | null, revision = 0) {
  return renderHook(
    (props: { id: string | null; revision: number }) =>
      useApiResource(props.id ? endpoints.session(props.id) : null, props.revision),
    { initialProps: { id, revision } },
  );
}

function api() {
  return new FakeApi()
    .on("/sessions/SES-008", sessionDetail(first))
    .on("/sessions/SES-006", sessionDetail(second));
}

it("does nothing without an endpoint", () => {
  const { result } = open(null);
  expect(result.current).toEqual({
    data: undefined,
    error: null,
    isLoading: false,
    isRefreshing: false,
  });
});

it("never shows the previous record while the next one loads", async () => {
  const release = api().hold("/sessions/SES-006");
  const { result, rerender } = open("SES-008");
  await waitFor(() => expect(result.current.data?.session_id).toBe("SES-008"));

  rerender({ id: "SES-006", revision: 0 });
  expect(result.current).toMatchObject({ data: undefined, isLoading: true });

  release();
  await waitFor(() => expect(result.current.data?.session_id).toBe("SES-006"));
});

it("ignores a late answer for a record that is no longer open", async () => {
  const release = api().hold("/sessions/SES-008");
  const { result, rerender } = open("SES-008");
  rerender({ id: "SES-006", revision: 0 });
  await waitFor(() => expect(result.current.data?.session_id).toBe("SES-006"));

  await act(async () => release());
  expect(result.current.data?.session_id).toBe("SES-006");
});

it.each([null, "SES-006"])("asks again when a record is reopened after %s", async (between) => {
  const backend = api();
  const { result, rerender } = open("SES-008");
  await waitFor(() => expect(result.current.data).toBeDefined());

  rerender({ id: between, revision: 0 });
  backend.on("/sessions/SES-008", sessionDetail({ ...first, scenario_key: "newer" }));
  rerender({ id: "SES-008", revision: 0 });
  expect(result.current).toMatchObject({ data: undefined, isLoading: true });
  await waitFor(() => expect(result.current.data?.scenario_key).toBe("newer"));
});

it("keeps the last data when a refresh fails", async () => {
  const backend = api();
  const { result, rerender } = open("SES-008");
  await waitFor(() => expect(result.current.data).toBeDefined());

  backend.isDown = true;
  rerender({ id: "SES-008", revision: 1 });
  expect(result.current).toMatchObject({ isRefreshing: true, isLoading: false });
  await waitFor(() => expect(result.current.error?.kind).toBe("network"));
  expect(result.current.data?.session_id).toBe("SES-008");
  expect(result.current.isRefreshing).toBe(false);
});

it("clears the error once a retry succeeds", async () => {
  const backend = api();
  backend.isDown = true;
  const { result, rerender } = open("SES-008");
  await waitFor(() => expect(result.current.error).not.toBeNull());

  backend.isDown = false;
  rerender({ id: "SES-008", revision: 1 });
  await waitFor(() => expect(result.current.data).toBeDefined());
  expect(result.current.error).toBeNull();
});
