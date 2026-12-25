import { Skeleton } from "@/components/ui/skeleton";
import { PRODUCT_NAME } from "@/lib/constants/notices";

import { SidebarBrand } from "./AppSidebar";

/** First paint, before the application has started. Same measures as the real shell. */
export function ShellPlaceholder() {
  return (
    <div className="flex min-h-dvh">
      <div className="hidden shrink-0 border-r bg-card md:block md:w-16 lg:w-64">
        <SidebarBrand isCollapsible />
      </div>
      <div className="flex-1">
        <div className="flex h-14 items-center border-b bg-card px-4 md:px-6">
          <p className="text-base font-bold md:text-lg">{PRODUCT_NAME}</p>
        </div>
        <div className="h-13 border-b bg-card" />
        <div className="grid gap-4 px-4 py-6 md:px-6">
          <Skeleton className="h-8 w-48" />
          <Skeleton className="h-48 rounded-lg" />
        </div>
      </div>
    </div>
  );
}
