"use client";

import { SearchX } from "lucide-react";
import Link from "next/link";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { useSession } from "@/features/session/SessionProvider";
import type { Resource } from "@/hooks/useApiResource";
import type { ApiError } from "@/lib/api/client";
import { PAGES } from "@/lib/constants/pages";

import { LoadFailure, MissingContent } from "./LoadFailure";
import { ModuleState } from "./ModuleState";

interface SessionBoundaryProps<Content> {
  /** Data that belongs to the current session. */
  resource: Resource<Content>;
  skeleton: ReactNode;
  children: (content: Content) => ReactNode;
}

/** Shows content of the current session, or explains why there is none. */
export function SessionBoundary<Content>({
  resource: { data, error },
  skeleton,
  children,
}: SessionBoundaryProps<Content>) {
  const { hasNoSessions } = useSession();
  if (hasNoSessions) return <NoSessions />;
  if (data === undefined) {
    if (error) return error.isWrongId ? <WrongId error={error} /> : <MissingContent error={error} />;
    return (
      <>
        <p role="status" className="sr-only">
          Loading…
        </p>
        {skeleton}
      </>
    );
  }
  return (
    <>
      {error && (
        <LoadFailure title="Older values are shown" error={error}>
          The data could not be refreshed.
        </LoadFailure>
      )}
      {children(data)}
    </>
  );
}

function NoSessions() {
  return (
    <ModuleState icon={SearchX} title="No sessions yet">
      A session appears here as soon as the API has received data for it. In demo mode, load a
      scenario on the{" "}
      <Link href={PAGES.overview.href} className="font-semibold text-primary underline">
        Overview
      </Link>{" "}
      page.
    </ModuleState>
  );
}

function WrongId({ error }: { error: ApiError }) {
  const { openNewestSession } = useSession();
  return (
    <div role="alert">
      <ModuleState
        tone="warning"
        title="This session could not be opened"
        action={<Button onClick={openNewestSession}>Open the newest session</Button>}
      >
        {error.message} Check the ID in the address.
      </ModuleState>
    </div>
  );
}
