import { act, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";

import { Timestamp } from "./Timestamp";

beforeEach(() => void vi.useFakeTimers());
afterEach(() => void vi.useRealTimers());

it("gains its date after midnight, so that an open page does not pass off old data as new", () => {
  vi.setSystemTime("2026-01-15T23:59:30Z");
  render(<Timestamp value="2026-01-15T23:50:00Z" />);
  expect(screen.getByText("23:50:00")).toBeVisible();

  act(() => vi.advanceTimersByTime(60_000));
  expect(screen.getByText("15 Jan 2026, 23:50:00")).toBeVisible();
});
