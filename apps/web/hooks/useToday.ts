"use client";

import { useSyncExternalStore } from "react";

import { formatDay } from "@/lib/format";

const CHECK_INTERVAL_MS = 60_000;

function subscribe(onChange: () => void) {
  const timer = setInterval(onChange, CHECK_INTERVAL_MS);
  return () => clearInterval(timer);
}

const today = () => formatDay(new Date());

/** The current day in the viewer's time zone. It changes at midnight, also on an open page. */
export function useToday(): string {
  return useSyncExternalStore(subscribe, today, today);
}
