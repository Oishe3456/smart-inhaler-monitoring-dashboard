"use client";

import { Camera, Hammer } from "lucide-react";

import { Skeleton } from "@/components/ui/skeleton";
import { useSession } from "@/features/session/SessionProvider";
import type { ModuleKey, ModuleProvenance } from "@/lib/api/types";
import { PAGES } from "@/lib/constants/pages";

import { ModuleState } from "./ModuleState";
import { PageHeader } from "./PageHeader";
import { ProvenanceCard } from "./ProvenanceCard";
import { SessionBoundary } from "./SessionBoundary";

interface ModulePageProps {
  module: ModuleKey;
  description: string;
  /** Milestone that adds the detailed view. */
  plannedMilestone: string;
  /** Limitation that must always be visible on this page. */
  notice?: string;
}

/** Frame of a module page: title, limitation, data source and content. */
export function ModulePage({ module, description, plannedMilestone, notice }: ModulePageProps) {
  const { detail } = useSession();
  const { title } = PAGES[module];
  const name = title.toLowerCase();
  return (
    <>
      <PageHeader title={title} description={description} />
      <div className="grid gap-4">
        {notice && (
          <p className="flex items-start gap-2 rounded-lg bg-info-surface px-4 py-3 text-base font-semibold text-info">
            <Camera aria-hidden="true" className="mt-0.5 size-5 shrink-0" />
            {notice}
          </p>
        )}
        <SessionBoundary resource={detail} skeleton={<Skeleton className="h-48 rounded-lg" />}>
          {({ modules }) => <DataSource name={name} provenance={modules[module]} />}
        </SessionBoundary>
        <ModuleState icon={Hammer} title={`The detailed ${name} view is not built yet`}>
          It is planned for milestone {plannedMilestone}.
        </ModuleState>
      </div>
    </>
  );
}

function DataSource({ name, provenance }: { name: string; provenance: ModuleProvenance }) {
  if (provenance.data_mode === "NO_DATA") {
    return (
      <ModuleState title={`No ${name} data for this session`}>
        The API has not received any {name} records for it.
      </ModuleState>
    );
  }
  return <ProvenanceCard provenance={provenance} />;
}
