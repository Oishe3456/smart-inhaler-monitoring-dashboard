"use client";

import { DatabaseZap, WifiOff } from "lucide-react";

import { Timestamp } from "@/components/shared/Timestamp";
import { Button } from "@/components/ui/button";
import { useSession } from "@/features/session/SessionProvider";

/** Appears while no current data can be loaded, and disappears by itself after the recovery. */
export function OutageBanner() {
  const { connection, overview } = useSession();
  if (!connection.hasOutage) return null;

  const isOffline = connection.state === "OFFLINE";
  const Icon = isOffline ? WifiOff : DatabaseZap;
  return (
    <div
      role="alert"
      className="flex flex-wrap items-center gap-x-4 gap-y-3 border-b bg-critical-surface px-4 py-3 text-critical md:px-6"
    >
      <Icon aria-hidden="true" className="size-5 shrink-0" />
      <p className="min-w-0 flex-1 basis-60 text-sm">
        <strong className="block text-base">
          {isOffline ? "The API cannot be reached." : "The database is not available."}
        </strong>
        {overview.data ? (
          <>
            You see the data loaded at <Timestamp value={overview.data.last_synced_at} />.
          </>
        ) : (
          "No data has been loaded for this session."
        )}{" "}
        The dashboard keeps trying.
      </p>
      <Button variant="outline" onClick={connection.check} className="text-foreground">
        Try again
      </Button>
    </div>
  );
}
