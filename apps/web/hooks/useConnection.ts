"use client";

import { useCallback, useEffect, useReducer, useRef } from "react";

import { fetchHealth, onSuspectedOutage } from "@/lib/api/client";

const ONLINE_INTERVAL_MS = 15_000;
const OUTAGE_INTERVAL_MS = 5_000;

export type ConnectionState = "CONNECTING" | "ONLINE" | "OFFLINE";

interface Status {
  /** Browser to API. Device connectivity is a different thing and is shown separately. */
  state: ConnectionState;
  isDatabaseAvailable: boolean;
  /** Grows by one after every outage. Data is loaded again when it changes. */
  recoveries: number;
}

export interface Connection extends Status {
  /** No current data can be loaded, because the API or its database is down. */
  hasOutage: boolean;
  check: () => void;
}

type Report = "healthy" | "database-down" | "unreachable";

function reduce(status: Status, report: Report): Status {
  if (report === "unreachable") {
    return status.state === "OFFLINE" ? status : { ...status, state: "OFFLINE" };
  }
  const isDatabaseAvailable = report === "healthy";
  const hasRecovered =
    status.state === "OFFLINE" || (isDatabaseAvailable && !status.isDatabaseAvailable);
  if (!hasRecovered && status.state === "ONLINE" && status.isDatabaseAvailable === isDatabaseAvailable) {
    return status;
  }
  return {
    state: "ONLINE",
    isDatabaseAvailable,
    recoveries: status.recoveries + (hasRecovered ? 1 : 0),
  };
}

/**
 * Watch the API by asking for its health: at an interval that shortens during an outage, and at
 * once when any request fails as it would in an outage.
 */
export function useConnection(): Connection {
  const [status, report] = useReducer(reduce, {
    state: "CONNECTING",
    isDatabaseAvailable: true,
    recoveries: 0,
  });

  const isChecking = useRef(false);
  const check = useCallback(() => {
    // Requests usually fail together. One question is enough.
    if (isChecking.current) return;
    isChecking.current = true;
    fetchHealth()
      .then(
        (health) => report(health.database === "ok" ? "healthy" : "database-down"),
        () => report("unreachable"),
      )
      .finally(() => {
        isChecking.current = false;
      });
  }, []);

  useEffect(check, [check]);
  useEffect(() => onSuspectedOutage(check), [check]);

  const isHealthy = status.state === "ONLINE" && status.isDatabaseAvailable;
  const hasOutage = status.state === "OFFLINE" || !status.isDatabaseAvailable;
  useEffect(() => {
    const checkIfVisible = () => {
      if (document.visibilityState === "visible") check();
    };
    const timer = setInterval(
      checkIfVisible,
      isHealthy ? ONLINE_INTERVAL_MS : OUTAGE_INTERVAL_MS,
    );
    document.addEventListener("visibilitychange", checkIfVisible);
    return () => {
      clearInterval(timer);
      document.removeEventListener("visibilitychange", checkIfVisible);
    };
  }, [check, isHealthy]);

  return { ...status, hasOutage, check };
}
