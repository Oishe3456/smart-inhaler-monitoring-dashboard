import { describe, expect, it } from "vitest";

import { formatDateTime, formatDay, formatFullTime, formatTime } from "./format";

const today = formatDay(new Date("2026-01-15T10:00:00Z"));

describe("formatTime", () => {
  it("shows only the time for today", () => {
    expect(formatTime("2026-01-15T09:31:05Z", today)).toBe("09:31:05");
  });

  it("adds the date when the time is from another day, so that old data is not mistaken for new", () => {
    expect(formatTime("2026-01-14T09:31:05Z", today)).toBe("14 Jan 2026, 09:31:05");
  });
});

it("formats a date with its time", () => {
  expect(formatDateTime("2026-01-15T09:24:30Z")).toBe("15 Jan 2026, 09:24");
});

it("names the time zone in the full form", () => {
  expect(formatFullTime("2026-01-15T09:24:30Z")).toMatch(/15 January 2026.*09:24:30 UTC/);
});
