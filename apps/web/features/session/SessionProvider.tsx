"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { createContext, type ReactNode, use, useEffect, useState } from "react";

import { type Resource, useApiResource } from "@/hooks/useApiResource";
import { type Connection, useConnection } from "@/hooks/useConnection";
import { endpoints } from "@/lib/api/endpoints";
import type { Overview, PatientSummary, SessionDetail, SessionSummary } from "@/lib/api/types";

interface SessionContextValue {
  connection: Connection;
  /** Patient and session on screen. `null` until they are known. */
  patientId: string | null;
  sessionId: string | null;
  /** The search for a session finished, and there is none. */
  hasNoSessions: boolean;
  patients: Resource<{ items: PatientSummary[] }>;
  /** Sessions of the current patient, newest first. */
  sessions: Resource<{ items: SessionSummary[] }>;
  overview: Resource<Overview>;
  detail: Resource<SessionDetail>;
  /** Changes whenever data has to be loaded again. Pass it to `useApiResource`. */
  revision: number;
  isRefreshing: boolean;
  refresh: () => void;
  openPatient: (patientId: string) => void;
  openSession: (patientId: string | null, sessionId: string) => void;
  openNewestSession: () => void;
  /** Link to another page that keeps the current session. */
  hrefFor: (path: string) => string;
}

const SessionContext = createContext<SessionContextValue | null>(null);

export function useSession(): SessionContextValue {
  const session = use(SessionContext);
  if (session === null) throw new Error("useSession needs a SessionProvider above it.");
  return session;
}

function addressOf(path: string, patientId: string | null, sessionId: string | null): string {
  const search = new URLSearchParams();
  if (patientId) search.set("patient", patientId);
  if (sessionId) search.set("session", sessionId);
  return search.size > 0 ? `${path}?${search}` : path;
}

/**
 * The address is the only state: `?patient=PAT-001&session=SES-008`. Reloading or sharing it opens
 * the same session. Without a session, the newest one is looked up and written into the address.
 */
export function SessionProvider({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const search = useSearchParams();
  const sessionId = search.get("session");
  const requestedPatientId = search.get("patient");

  const connection = useConnection();
  const [refreshCount, setRefreshCount] = useState(0);
  const revision = refreshCount + connection.recoveries;

  const newest = useApiResource(
    sessionId ? null : endpoints.newestSession(requestedPatientId),
    revision,
  );
  const overview = useApiResource(sessionId ? endpoints.overview(sessionId) : null, revision);
  const detail = useApiResource(sessionId ? endpoints.session(sessionId) : null, revision);
  const patients = useApiResource(endpoints.patients(), revision);

  // A session belongs to exactly one patient, so its answer overrules the address.
  const owner = overview.data?.patient_id ?? detail.data?.patient_id ?? null;
  const patientId = owner ?? requestedPatientId;
  const sessions = useApiResource(patientId ? endpoints.sessionsOf(patientId) : null, revision);

  const found = sessionId ? null : (newest.data?.items[0] ?? null);
  const hasNoSessions = !sessionId && newest.data?.items.length === 0;

  let correctAddress: string | null = null;
  if (found) {
    correctAddress = addressOf(pathname, found.patient_id, found.session_id);
  } else if (owner && owner !== requestedPatientId) {
    correctAddress = addressOf(pathname, owner, sessionId);
  }
  useEffect(() => {
    if (correctAddress) router.replace(correctAddress, { scroll: false });
  }, [correctAddress, router]);

  /** Until the session is known, everything about it counts as loading. */
  function afterLookup<Content>(resource: Resource<Content>): Resource<Content> {
    if (sessionId) return resource;
    return { ...resource, error: newest.error, isLoading: !hasNoSessions && !newest.error };
  }

  return (
    <SessionContext
      value={{
        connection,
        patientId,
        sessionId,
        hasNoSessions,
        patients,
        sessions,
        overview: afterLookup(overview),
        detail: afterLookup(detail),
        revision,
        isRefreshing: overview.isRefreshing || detail.isRefreshing || newest.isRefreshing,
        refresh: () => {
          setRefreshCount((count) => count + 1);
          connection.check();
        },
        openPatient: (patient) => router.push(addressOf(pathname, patient, null)),
        openSession: (patient, session) => router.push(addressOf(pathname, patient, session)),
        openNewestSession: () => router.push(pathname),
        hrefFor: (path) => addressOf(path, patientId, sessionId),
      }}
    >
      {children}
    </SessionContext>
  );
}
