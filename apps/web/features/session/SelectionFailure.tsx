"use client";

import { LoadFailure } from "@/components/shared/LoadFailure";

import { useSession } from "./SessionProvider";

/** Explains on every page why the selection in the header is incomplete. */
export function SelectionFailure() {
  const { patients, sessions } = useSession();
  // An unknown patient in the address also has no sessions. The page itself explains that.
  const sessionsError = sessions.error?.isWrongId ? null : sessions.error;
  const error = patients.error ?? sessionsError;
  if (!error) return null;

  let missing = "list of sessions";
  if (patients.error) missing = sessionsError ? "lists of patients and sessions" : "list of patients";
  return (
    <div className="mb-6 empty:hidden">
      <LoadFailure title="The selection may be incomplete" error={error}>
        The {missing} could not be loaded.
      </LoadFailure>
    </div>
  );
}
