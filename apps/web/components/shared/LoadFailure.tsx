"use client";

import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { useSession } from "@/features/session/SessionProvider";
import type { ApiError } from "@/lib/api/client";

import { ModuleState } from "./ModuleState";

interface LoadFailureProps {
  title: string;
  error: ApiError;
  /** What it means here, in front of the message of the API. */
  children?: ReactNode;
}

/**
 * Says that something could not be loaded and offers another attempt. Silent during an outage: the
 * banner of the shell explains that once for the whole page.
 */
export function LoadFailure({ title, error, children }: LoadFailureProps) {
  const { connection, refresh, isRefreshing } = useSession();
  if (connection.hasOutage) return null;
  return (
    <div role="alert">
      <ModuleState
        tone="warning"
        title={title}
        action={
          <Button variant="outline" onClick={refresh} aria-busy={isRefreshing}>
            Try again
          </Button>
        }
      >
        {children} {error.message}
        {/* Leads a developer to the matching line in the API log. */}
        {error.requestId && <span className="mt-1 block">Request {error.requestId}</span>}
      </ModuleState>
    </div>
  );
}

/** Stands in for content that has never been loaded. */
export function MissingContent({ error }: { error: ApiError }) {
  const { connection } = useSession();
  if (!connection.hasOutage) {
    return <LoadFailure title="This part could not be loaded" error={error} />;
  }
  return (
    <ModuleState title="Not loaded">
      This part loads by itself as soon as the connection is back.
    </ModuleState>
  );
}
