import type { Metadata } from "next";

import { ModulePage } from "@/components/shared/ModulePage";
import { CAMERA_NOTICE } from "@/lib/constants/notices";
import { PAGES } from "@/lib/constants/pages";

export const metadata: Metadata = { title: PAGES.technique.title };

export default function Page() {
  return (
    <ModulePage
      module="technique"
      description="Mouth and inhaler position while the inhaler is used."
      plannedMilestone="M7"
      notice={CAMERA_NOTICE}
    />
  );
}
