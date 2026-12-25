"use client";

import { useEffect, useRef, useState } from "react";

import { Card } from "@/components/shared/Card";
import { MissingContent } from "@/components/shared/LoadFailure";
import { StatusBadge } from "@/components/status/StatusBadge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { useSession } from "@/features/session/SessionProvider";
import { useApiResource } from "@/hooks/useApiResource";
import { activateScenario, type ApiError, toApiError } from "@/lib/api/client";
import { endpoints } from "@/lib/api/endpoints";
import type { Scenario } from "@/lib/api/types";

/** Loading a scenario creates a new session with synthetic data. Exists only in demo mode. */
export function DemoScenarios() {
  const { revision } = useSession();
  const { data, error } = useApiResource(endpoints.scenarios(), revision);
  if (error?.status === 404) return null;
  return (
    <Card title="Demo scenarios">
      <p className="-mt-3 max-w-prose text-sm text-muted-foreground">
        Each one creates a new session with synthetic data. Nothing here comes from a person or a
        device.
      </p>
      {data && <ScenarioList scenarios={data} />}
      {!data && error && <MissingContent error={error} />}
      {!data && !error && <Skeleton className="h-64" />}
    </Card>
  );
}

interface Outcome {
  scenario: Scenario;
  /** Set when the scenario was loaded. */
  sessionId?: string;
  isOpened?: boolean;
  error?: ApiError;
}

function describeSuccess(
  { scenario, sessionId, isOpened }: Outcome,
  openSessionId: string | null,
): string | null {
  if (!sessionId) return null;
  if (sessionId === openSessionId) return `Session ${sessionId} is open: ${scenario.title}.`;
  if (isOpened) return null;
  return `Session ${sessionId} was created: ${scenario.title}. It was not opened, because you chose another session.`;
}

function ScenarioList({ scenarios }: { scenarios: Scenario[] }) {
  const { sessionId, detail, openSession, refresh } = useSession();
  const [loading, setLoading] = useState<Scenario | null>(null);
  const [outcome, setOutcome] = useState<Outcome | null>(null);

  // What is open when an answer arrives. `undefined` after the user has left the page.
  const openNow = useRef<string | null>(undefined);
  useEffect(() => {
    openNow.current = sessionId;
    return () => {
      openNow.current = undefined;
    };
  }, [sessionId]);

  async function load(scenario: Scenario) {
    if (loading) return;
    setLoading(scenario);
    setOutcome(null);
    try {
      const created = await activateScenario(scenario.key);
      // A newer choice of the user wins. Without a session before, the dashboard itself opened one.
      const isOpened =
        openNow.current !== undefined && (sessionId === null || openNow.current === sessionId);
      setOutcome({ scenario, sessionId: created.session_id, isOpened });
      if (isOpened) openSession(created.patient_id, created.session_id);
      refresh();
    } catch (reason) {
      setOutcome({ scenario, error: toApiError(reason) });
    }
    setLoading(null);
  }

  return (
    <>
      <p role="status" className="text-sm font-semibold text-ok empty:hidden">
        {outcome && describeSuccess(outcome, sessionId)}
      </p>
      {outcome?.error && (
        <p role="alert" className="rounded-md bg-critical-surface px-3 py-2 text-sm text-critical">
          <strong>{outcome.scenario.title}</strong> was not loaded. {outcome.error.message}
        </p>
      )}
      <ul className="grid gap-x-8 xl:grid-cols-2">
        {scenarios.map((scenario) => {
          const action = loading === scenario ? "Loading…" : "Load";
          return (
            <li
              key={scenario.key}
              className="flex items-center justify-between gap-4 border-t py-3"
            >
              <div className="min-w-0">
                <p className="flex flex-wrap items-center gap-x-2 gap-y-1 text-base font-semibold">
                  <span>{scenario.title}</span>
                  {detail.data?.scenario_key === scenario.key && (
                    <StatusBadge tone="info">Open now</StatusBadge>
                  )}
                </p>
                <p className="text-sm text-muted-foreground">{scenario.description}</p>
              </div>
              <Button
                variant="outline"
                aria-label={`${action} ${scenario.title}`}
                onClick={() => load(scenario)}
                // The pressed button keeps the keyboard focus, so it is not disabled natively.
                disabled={loading !== null && loading !== scenario}
                aria-disabled={loading === scenario}
              >
                {action}
              </Button>
            </li>
          );
        })}
      </ul>
    </>
  );
}
