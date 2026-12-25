import { expect, it } from "vitest";

import type { DeviceState, Overview } from "@/lib/api/types";
import { overview, sessions } from "@/test/fixtures";

import { summariseModules } from "./summaries";

const base = overview(sessions[0]);

function summary(key: string, changes: Partial<Overview> = {}, device: DeviceState = "ONLINE") {
  const found = summariseModules({ ...base, ...changes }, device).find((item) => item.key === key);
  if (!found) throw new Error(`no summary for ${key}`);
  return found;
}

it("covers the four modules in navigation order", () => {
  expect(summariseModules(base, "ONLINE").map((item) => item.key)).toEqual([
    "risk",
    "environment",
    "airflow",
    "technique",
  ]);
});

it("translates results into plain words", () => {
  expect(summary("risk", { risk_level: "HIGH" })).toMatchObject({
    headline: "High risk",
    tone: "critical",
  });
  expect(summary("airflow", { airflow_rating: "POOR" }).headline).toBe("Poor airflow");
  expect(summary("technique", { technique_result: "WRONG_INHALER_POSITION" }).headline).toBe(
    "Wrong inhaler position",
  );
  expect(summary("technique", { technique_result: "UNABLE_TO_DETERMINE" })).toMatchObject({
    headline: "Unable to determine",
    tone: "neutral",
  });
});

it("names the metrics that are out of range", () => {
  expect(summary("environment", { environment_out_of_range: ["PM25"] })).toMatchObject({
    headline: "1 metric out of range",
    detail: "PM2.5",
    tone: "warning",
  });
  expect(summary("environment", { environment_out_of_range: ["PM25", "HUMIDITY"] })).toMatchObject({
    headline: "2 metrics out of range",
    detail: "PM2.5, Humidity",
  });
});

it("does not claim that metrics without a limit are fine", () => {
  const item = summary("environment");
  expect(item.headline).toBe("Within configured limits");
  expect(item.detail).toMatch(/without a limit/);
});

it("gives no all-clear when no reading could be compared with a limit", () => {
  expect(summary("environment", { environment_out_of_range: null })).toMatchObject({
    headline: "Limits not configured",
    tone: "neutral",
    detail: "The readings are not judged.",
  });
});

it("gives no all-clear unless the device is known to be online", () => {
  expect(summary("environment", {}, "ONLINE").tone).toBe("ok");
  expect(summary("environment", {}, "OFFLINE")).toMatchObject({
    tone: "neutral",
    detail: expect.stringMatching(/device offline/i),
  });
  expect(summary("environment", {}, "UNKNOWN")).toMatchObject({
    tone: "neutral",
    detail: expect.stringMatching(/device state unknown/i),
  });
});

it("still warns about the last values of an offline device", () => {
  const outOfRange = summary("environment", { environment_out_of_range: ["PM25"] }, "OFFLINE");
  expect(outOfRange.tone).toBe("warning");
  expect(outOfRange.detail).toMatch(/PM2\.5.*device offline/i);
});

it("separates 'no data' from 'not rated'", () => {
  expect(summary("airflow", { airflow_rating: null })).toMatchObject({
    headline: "Not rated",
    tone: "neutral",
  });
  const nothing = {
    risk: "NO_DATA",
    environment: "NO_DATA",
    airflow: "NO_DATA",
    technique: "NO_DATA",
  } as const;
  for (const item of summariseModules(
    { ...base, module_modes: nothing, airflow_rating: null },
    "UNKNOWN",
  )) {
    expect(item).toMatchObject({ headline: "No data", tone: "neutral" });
  }
});
