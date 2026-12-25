import type { Metadata } from "next";

import { ModulePage } from "@/components/shared/ModulePage";
import { PAGES } from "@/lib/constants/pages";

export const metadata: Metadata = { title: PAGES.risk.title };

export default function Page() {
  return (
    <ModulePage
      module="risk"
      description="Predicted risk level, its confidence and the factors behind it."
      plannedMilestone="M4"
    />
  );
}
