import { Hammer } from "lucide-react";
import type { Metadata } from "next";

import { ModuleState } from "@/components/shared/ModuleState";
import { PageHeader } from "@/components/shared/PageHeader";
import { PAGES } from "@/lib/constants/pages";

export const metadata: Metadata = { title: PAGES.alerts.title };

export default function Page() {
  return (
    <>
      <PageHeader
        title={PAGES.alerts.title}
        description="Alerts raised by the rules, and what happened to each notification."
      />
      <ModuleState icon={Hammer} title="Alerts are not evaluated yet">
        The rules start with milestone M5. The alert table and the simulated notifications follow in
        M8. An empty list here would wrongly look like an all-clear.
      </ModuleState>
    </>
  );
}
