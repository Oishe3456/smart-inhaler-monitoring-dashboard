import type { Metadata } from "next";

import { OverviewPage } from "@/features/overview/OverviewPage";
import { PAGES } from "@/lib/constants/pages";

export const metadata: Metadata = { title: PAGES.overview.title };

export default function Page() {
  return <OverviewPage />;
}
