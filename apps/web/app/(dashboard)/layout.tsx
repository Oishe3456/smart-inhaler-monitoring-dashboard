import { Suspense } from "react";

import { AppShell } from "@/components/layout/AppShell";
import { ShellPlaceholder } from "@/components/layout/ShellPlaceholder";

/** The session comes from the address, which is unknown while the page is prerendered. */
export default function DashboardLayout({ children }: LayoutProps<"/">) {
  return (
    <Suspense fallback={<ShellPlaceholder />}>
      <AppShell>{children}</AppShell>
    </Suspense>
  );
}
