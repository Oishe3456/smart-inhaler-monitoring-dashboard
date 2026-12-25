"use client";

import { Timestamp } from "@/components/shared/Timestamp";
import { ConnectionIndicator } from "@/components/status/ConnectionIndicator";
import { DataModeBadge } from "@/components/status/DataModeBadge";
import { Skeleton } from "@/components/ui/skeleton";
import { PatientSessionSelector } from "@/features/session/PatientSessionSelector";
import { useSession } from "@/features/session/SessionProvider";
import { PRODUCT_NAME } from "@/lib/constants/notices";

import { MobileNavigation } from "./MobileNavigation";

/**
 * Two rows: what this is and how far to trust it, then whose data is shown. `contents` lets each
 * row stick on its own, because on phones only the first one stays visible while scrolling.
 */
export function AppHeader() {
  const { connection } = useSession();
  return (
    <header className="contents">
      <div className="sticky top-0 z-30 border-b bg-card md:flex md:h-14 md:items-center md:gap-4 md:px-6">
        <div className="flex min-h-14 flex-1 items-center gap-2 px-4 md:px-0">
          <MobileNavigation />
          <p className="flex-1 text-base leading-tight font-bold text-balance md:text-lg md:leading-tight">
            {PRODUCT_NAME}
          </p>
          <ConnectionIndicator state={connection.state} />
        </div>
        <DashboardMode />
      </div>
      <div className="z-20 flex flex-col gap-3 border-b bg-card px-4 py-3 md:sticky md:top-14 md:flex-row md:items-center md:justify-between md:px-6 md:py-2">
        <PatientSessionSelector />
        <LastSynced />
      </div>
    </header>
  );
}

const MODE_PLACE = "w-full justify-center rounded-none border-x-0 md:w-auto md:rounded-lg md:border-x";

/** Says nothing about the mode until the API has answered. */
function DashboardMode() {
  const { overview, hasNoSessions } = useSession();
  if (hasNoSessions) return <DataModeBadge size="lg" mode="NO_DATA" className={MODE_PLACE} />;
  if (overview.data) {
    return <DataModeBadge size="lg" mode={overview.data.data_mode} className={MODE_PLACE} />;
  }
  if (overview.isLoading) {
    return <Skeleton className="h-10 w-full rounded-none md:w-44 md:rounded-lg" />;
  }
  return (
    <p className="flex h-10 items-center justify-center border-t bg-muted px-4 text-base font-bold text-muted-foreground md:rounded-lg md:border">
      Data mode unknown
    </p>
  );
}

function LastSynced() {
  const { overview, hasNoSessions } = useSession();
  let time = <>Unavailable</>;
  if (hasNoSessions) time = <>No data</>;
  else if (overview.data) time = <Timestamp value={overview.data.last_synced_at} />;
  else if (overview.isLoading) time = <Skeleton className="inline-block h-4 w-16 align-middle" />;
  return (
    <p className="shrink-0 text-sm">
      <span className="text-muted-foreground">Last synced</span>{" "}
      <span className="font-semibold">{time}</span>
    </p>
  );
}
