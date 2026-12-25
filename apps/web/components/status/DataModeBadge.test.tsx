import { render, screen } from "@testing-library/react";
import { expect, it } from "vitest";

import type { AggregateMode } from "@/lib/api/types";

import { DataModeBadge } from "./DataModeBadge";

const expected: [AggregateMode, string][] = [
  ["SIMULATED", "SIMULATED"],
  ["MIXED", "MIXED – includes simulated data"],
  ["REAL", "REAL"],
  ["NO_DATA", "NO DATA"],
];

it.each(expected)("states mode %s in words and with an icon", (mode, text) => {
  const { container } = render(<DataModeBadge mode={mode} />);
  expect(screen.getByText(text)).toBeVisible();
  expect(container.querySelector("svg")).toHaveAttribute("aria-hidden", "true");
});

it("uses a different treatment for every mode, so MIXED can never pass for REAL", () => {
  const looks = expected.map(([mode]) => {
    const { container } = render(<DataModeBadge mode={mode} size="lg" />);
    return (container.firstElementChild as HTMLElement).className;
  });
  expect(new Set(looks).size).toBe(expected.length);
});
