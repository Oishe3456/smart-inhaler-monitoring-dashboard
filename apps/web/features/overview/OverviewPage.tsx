"use client";

import { LoadFailure } from "@/components/shared/LoadFailure";
import { PageHeader } from "@/components/shared/PageHeader";
import { SessionBoundary } from "@/components/shared/SessionBoundary";
import { Skeleton } from "@/components/ui/skeleton";
import { useSession } from "@/features/session/SessionProvider";
import { combineResources, type Resource, useApiResource } from "@/hooks/useApiResource";
import { endpoints } from "@/lib/api/endpoints";
import type { DeviceList, DeviceStatus, Overview, SessionDetail } from "@/lib/api/types";
import { PAGES } from "@/lib/constants/pages";

import { DemoScenarios } from "./DemoScenarios";
import { ModuleSummaryCard } from "./ModuleSummaryCard";
import { SessionStatus } from "./SessionStatus";
import { summariseModules } from "./summaries";

const CARD_GRID = "grid gap-4 md:grid-cols-2 xl:grid-cols-4";

export function OverviewPage() {
  const { overview, detail, revision } = useSession();
  const devices = useApiResource(endpoints.devices(), revision);
  return (
    <>
      <PageHeader
        title={PAGES.overview.title}
        description="Latest result of each module in the selected session."
      />
      <div className="grid gap-4">
        <SessionBoundary resource={combineResources(overview, detail)} skeleton={<Placeholder />}>
          {([results, { modules }]) => (
            <Results overview={results} modules={modules} devices={devices} />
          )}
        </SessionBoundary>
        <DemoScenarios />
      </div>
    </>
  );
}

interface ResultsProps {
  overview: Overview;
  modules: SessionDetail["modules"];
  devices: Resource<DeviceList>;
}

function Results({ overview, modules, devices }: ResultsProps) {
  const { connection } = useSession();
  const sourceId = modules.environment.source?.source_id;
  let device: DeviceStatus | undefined = devices.data?.items.find(
    (item) => item.source_id === sourceId,
  );
  // A state from before an outage or a failed reload may no longer be true.
  if (device && (devices.error || connection.hasOutage)) device = { ...device, state: "UNKNOWN" };
  return (
    <>
      <div className={CARD_GRID}>
        {summariseModules(overview, device?.state ?? "UNKNOWN").map((summary) =>
          summary.key === "environment" && devices.isLoading ? (
            <CardPlaceholder key={summary.key} />
          ) : (
            <ModuleSummaryCard
              key={summary.key}
              summary={summary}
              provenance={modules[summary.key]}
            />
          ),
        )}
      </div>
      {devices.error && (
        <LoadFailure title="The device state could not be loaded" error={devices.error} />
      )}
      <SessionStatus
        overview={overview}
        environmentDevice={device}
        isDeviceLoading={devices.isLoading}
      />
    </>
  );
}

function CardPlaceholder() {
  return <Skeleton className="h-48 rounded-lg" />;
}

function Placeholder() {
  return (
    <>
      <div className={CARD_GRID}>
        {["risk", "environment", "airflow", "technique"].map((key) => (
          <CardPlaceholder key={key} />
        ))}
      </div>
      <Skeleton className="h-36 rounded-lg" />
    </>
  );
}
