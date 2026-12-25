import type { Metadata } from "next";

import { ModulePage } from "@/components/shared/ModulePage";
import { PAGES } from "@/lib/constants/pages";

export const metadata: Metadata = { title: PAGES.environment.title };

export default function Page() {
  return (
    <ModulePage
      module="environment"
      description="Eight air and climate metrics, compared with the configured limits."
      plannedMilestone="M5"
    />
  );
}
