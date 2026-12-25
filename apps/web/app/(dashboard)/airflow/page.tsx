import type { Metadata } from "next";

import { ModulePage } from "@/components/shared/ModulePage";
import { PAGES } from "@/lib/constants/pages";

export const metadata: Metadata = { title: PAGES.airflow.title };

export default function Page() {
  return (
    <ModulePage
      module="airflow"
      description="Peak flow, duration and volume of the inhalation."
      plannedMilestone="M6"
    />
  );
}
